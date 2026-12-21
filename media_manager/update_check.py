"""Compare the running MediaManager image with the latest image on GHCR.

The project ships container images through the GitHub Container Registry. The
dashboard shows an update card when the registry has a newer image than the one
currently running. Comparing manifest digests (instead of only version strings)
keeps the check correct for rolling ``latest`` tags and development builds.
"""

import asyncio
import logging
import os
import re
import time
from typing import Annotated, Any

import httpx
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from media_manager.auth.db import User
from media_manager.auth.users import current_active_user

log = logging.getLogger(__name__)

router = APIRouter()

GHCR_REGISTRY = "https://ghcr.io"
DEFAULT_IMAGE = "qabaha4/mediamanager"
IMAGE_ENV_VAR = "MEDIAMANAGER_UPDATE_IMAGE"

CACHE_TTL_SECONDS = 15 * 60
REQUEST_TIMEOUT = httpx.Timeout(10.0, connect=5.0)
MANIFEST_ACCEPT = (
    "application/vnd.oci.image.index.v1+json, "
    "application/vnd.docker.distribution.manifest.list.v2+json, "
    "application/vnd.oci.image.manifest.v1+json, "
    "application/vnd.docker.distribution.manifest.v2+json"
)
ARCH_SUFFIXES = ("-amd64", "-arm64")

_SEMVER_TAG = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)$")
_DEV_TAG = re.compile(r"^dev-(\d{4})\.(\d{2})\.(\d{2})-(\d+)$")

CurrentActiveUser = Annotated[User, Depends(current_active_user)]


class UpdateInfo(BaseModel):
    """Result of comparing the running image with the registry."""

    installed_version: str
    latest_version: str | None = None
    update_available: bool = False
    image: str
    url: str


_cache: dict[str, tuple[float, UpdateInfo]] = {}
_cache_lock = asyncio.Lock()


def image_repository() -> str:
    """Return the container image repository that should be checked."""
    return os.getenv(IMAGE_ENV_VAR, DEFAULT_IMAGE).strip().strip("/")


def _package_url(image: str) -> str:
    owner, _, name = image.partition("/")
    if not name:
        return f"https://github.com/{image}/pkgs/container/{image}"
    return f"https://github.com/{owner}/{name}/pkgs/container/{name}"


def _version_key(tag: str) -> tuple[int, tuple[int, ...]] | None:
    """Return a sortable key for semver and ``dev-YYYY.MM.DD-N`` tags."""
    if tag.endswith(ARCH_SUFFIXES):
        return None
    semver = _SEMVER_TAG.fullmatch(tag)
    if semver:
        return (2, tuple(int(part) for part in semver.groups()))
    dev = _DEV_TAG.fullmatch(tag)
    if dev:
        return (1, tuple(int(part) for part in dev.groups()))
    return None


def _version_tags(tags: list[str]) -> list[str]:
    return [tag for tag in tags if _version_key(tag) is not None]


def _newest_version(tags: list[str]) -> str | None:
    candidates = _version_tags(tags)
    if not candidates:
        return None
    return max(candidates, key=lambda tag: _version_key(tag) or (0, ()))


async def _fetch_tags(
    client: httpx.AsyncClient, image: str, headers: dict[str, str]
) -> list[str]:
    tags: list[str] = []
    url: str | None = f"{GHCR_REGISTRY}/v2/{image}/tags/list"
    params: dict[str, Any] | None = {"n": 1000}
    for _ in range(10):
        if url is None:
            break
        response = await client.get(url, headers=headers, params=params)
        response.raise_for_status()
        payload = response.json()
        tags.extend(tag for tag in payload.get("tags") or [] if isinstance(tag, str))

        # Follow pagination when the registry returns more than one page.
        link = response.headers.get("link", "")
        match = re.search(r'<([^>]+)>;\s*rel="next"', link)
        url = match.group(1) if match else None
        params = None
    return tags


async def _manifest_digest(
    client: httpx.AsyncClient, image: str, tag: str, headers: dict[str, str]
) -> str | None:
    response = await client.get(
        f"{GHCR_REGISTRY}/v2/{image}/manifests/{tag}", headers=headers
    )
    if response.status_code == httpx.codes.NOT_FOUND:
        return None
    response.raise_for_status()
    return response.headers.get("docker-content-digest")


async def _resolve_latest_version(
    client: httpx.AsyncClient,
    image: str,
    tags: list[str],
    latest_digest: str | None,
    headers: dict[str, str],
) -> str | None:
    """Find the version tag that currently points at the ``latest`` image."""
    candidates = sorted(
        _version_tags(tags),
        key=lambda tag: _version_key(tag) or (0, ()),
        reverse=True,
    )
    if latest_digest:
        for tag in candidates[:10]:
            digest = await _manifest_digest(client, image, tag, headers)
            if digest == latest_digest:
                return tag
    return candidates[0] if candidates else None


async def _query_update_info(installed_version: str) -> UpdateInfo:
    image = image_repository()
    info = UpdateInfo(
        installed_version=installed_version,
        image=image,
        url=_package_url(image),
    )
    try:
        async with httpx.AsyncClient(
            timeout=REQUEST_TIMEOUT, follow_redirects=True
        ) as client:
            token_response = await client.get(
                f"{GHCR_REGISTRY}/token",
                params={
                    "service": "ghcr.io",
                    "scope": f"repository:{image}:pull",
                },
            )
            token_response.raise_for_status()
            token = token_response.json()["token"]
            headers = {
                "Authorization": f"Bearer {token}",
                "Accept": MANIFEST_ACCEPT,
            }

            tags = await _fetch_tags(client, image, headers)
            latest_digest = await _manifest_digest(client, image, "latest", headers)
            info.latest_version = await _resolve_latest_version(
                client, image, tags, latest_digest, headers
            )

            installed_tag = installed_version.removeprefix("v")
            installed_digest = None
            if installed_tag in tags:
                installed_digest = await _manifest_digest(
                    client, image, installed_tag, headers
                )

            if installed_digest and latest_digest:
                info.update_available = installed_digest != latest_digest
            else:
                installed_key = _version_key(installed_tag)
                latest_key = (
                    _version_key(info.latest_version) if info.latest_version else None
                )
                if installed_key and latest_key:
                    info.update_available = installed_key < latest_key
    except (httpx.HTTPError, KeyError, TypeError, ValueError) as exc:
        log.warning("Could not check %s for updates: %s", image, exc)
    return info


async def check_for_update(installed_version: str | None = None) -> UpdateInfo:
    """Return cached update information for the running MediaManager image."""
    installed = (
        installed_version or os.getenv("PUBLIC_VERSION") or "unknown"
    ).strip()
    image = image_repository()
    cache_key = f"{image}::{installed}"

    now = time.monotonic()
    cached = _cache.get(cache_key)
    if cached and now - cached[0] < CACHE_TTL_SECONDS:
        return cached[1]

    async with _cache_lock:
        cached = _cache.get(cache_key)
        if cached and time.monotonic() - cached[0] < CACHE_TTL_SECONDS:
            return cached[1]
        info = await _query_update_info(installed)
        _cache[cache_key] = (time.monotonic(), info)
        return info


@router.get("/update")
async def get_update_info(_: CurrentActiveUser) -> UpdateInfo:
    """Check whether a newer MediaManager container image is available."""
    return await check_for_update()
