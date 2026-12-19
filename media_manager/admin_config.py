"""Admin-only runtime configuration for external integrations.

Lets a superuser view/update the qBittorrent and Jackett settings from the
web admin panel instead of hand-editing ``config.toml``. Values are written
back to the ``config.toml`` sections ``[torrents.qbittorrent]`` and
``[indexers.jackett]`` (preserving the rest of the file), and take effect
immediately: both the download manager and the indexer service re-read
``MediaManagerConfig()`` whenever they are constructed per request.
Secrets are never returned by the GET endpoints; on update, a blank/absent
secret keeps the stored value.
"""

import asyncio
import json
import logging
import os
import re
import tempfile
import time
import tomllib
from pathlib import Path
from typing import Any

import requests
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, field_validator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from media_manager.auth.db import AuditLog
from media_manager.auth.users import current_superuser
from media_manager.database import get_async_session
from media_manager.config import MediaManagerConfig, config_path
from media_manager.indexer.config import JackettConfig, ProwlarrConfig
from media_manager.notification.config import (
    EmailConfig,
    GotifyConfig,
    NtfyConfig,
    PushoverConfig,
)
from media_manager.torrent.config import (
    QbittorrentConfig,
    SabnzbdConfig,
    TransmissionConfig,
)
from media_manager.theme import (
    AppearancePublic,
    AppearanceUpdate,
    current_appearance,
)

log = logging.getLogger(__name__)

router = APIRouter()


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------


class QbittorrentPublic(BaseModel):
    enabled: bool
    host: str
    port: int
    username: str
    password_set: bool
    category_name: str
    category_save_path: str


class JackettPublic(BaseModel):
    enabled: bool
    url: str
    api_key_set: bool
    indexers: list[str]
    timeout_seconds: int


class ProwlarrPublic(BaseModel):
    enabled: bool
    url: str
    api_key_set: bool
    timeout_seconds: int


class TransmissionPublic(BaseModel):
    enabled: bool
    host: str
    port: int
    username: str
    password_set: bool
    https_enabled: bool
    path: str


class SabnzbdPublic(BaseModel):
    enabled: bool
    host: str
    port: int
    api_key_set: bool
    base_path: str


class SmtpPublic(BaseModel):
    smtp_host: str
    smtp_port: int
    smtp_user: str
    smtp_password_set: bool
    from_email: str
    use_tls: bool


class EmailNotificationsPublic(BaseModel):
    enabled: bool
    emails: list[str]


class GotifyPublic(BaseModel):
    enabled: bool
    url: str
    api_key_set: bool


class NtfyPublic(BaseModel):
    enabled: bool
    url: str


class PushoverPublic(BaseModel):
    enabled: bool
    api_key_set: bool
    user_set: bool


class NotificationsPublic(BaseModel):
    smtp_config: SmtpPublic
    email_notifications: EmailNotificationsPublic
    gotify: GotifyPublic
    ntfy: NtfyPublic
    pushover: PushoverPublic


class TitleScoringRulePublic(BaseModel):
    name: str
    keywords: list[str]
    score_modifier: int
    negate: bool


class FlagScoringRulePublic(BaseModel):
    name: str
    flags: list[str]
    score_modifier: int
    negate: bool


class ScoringRuleSetPublic(BaseModel):
    name: str
    libraries: list[str]
    rule_names: list[str]


class ScoringRulesPublic(BaseModel):
    title_scoring_rules: list[TitleScoringRulePublic]
    indexer_flag_scoring_rules: list[FlagScoringRulePublic]
    scoring_rule_sets: list[ScoringRuleSetPublic]


class LibraryPublic(BaseModel):
    name: str
    path: str


class LibrariesPublic(BaseModel):
    tv_libraries: list[LibraryPublic]
    movie_libraries: list[LibraryPublic]


class AuthPublic(BaseModel):
    registration_enabled: bool
    email_password_resets: bool
    forgot_password_enabled: bool
    oidc_enabled: bool
    oidc_client_id: str
    oidc_client_secret_set: bool
    oidc_configuration_endpoint: str
    oidc_name: str


class IntegrationsPublic(BaseModel):
    qbittorrent: QbittorrentPublic
    jackett: JackettPublic
    prowlarr: ProwlarrPublic
    transmission: TransmissionPublic
    sabnzbd: SabnzbdPublic
    notifications: NotificationsPublic
    scoring_rules: ScoringRulesPublic
    libraries: LibrariesPublic
    auth: AuthPublic
    appearance: AppearancePublic


class QbittorrentUpdate(BaseModel):
    enabled: bool = False
    host: str = Field(default="localhost", min_length=1)
    port: int = Field(default=8080, ge=1, le=65535)
    username: str = "admin"
    # None or "" means "keep the stored password".
    password: str | None = None
    category_name: str = "MediaManager"
    category_save_path: str = "/data/torrents"

    @field_validator("host", "username", "category_name", "category_save_path")
    @classmethod
    def _strip(cls, value: str) -> str:
        return value.strip()


class JackettUpdate(BaseModel):
    enabled: bool = False
    url: str = Field(default="http://localhost:9117", min_length=1)
    # None or "" means "keep the stored api key".
    api_key: str | None = None
    indexers: list[str] = ["all"]
    timeout_seconds: int = Field(default=60, ge=1, le=600)

    @field_validator("url")
    @classmethod
    def _normalize_url(cls, value: str) -> str:
        return value.strip().rstrip("/")

    @field_validator("indexers")
    @classmethod
    def _normalize_indexers(cls, value: list[str]) -> list[str]:
        cleaned = [item.strip() for item in value if item and item.strip()]
        return cleaned or ["all"]


def _clean_url(value: str) -> str:
    return value.strip().rstrip("/")


def _clean_list(value: list[str]) -> list[str]:
    return [item.strip() for item in value if item and item.strip()]


class ProwlarrUpdate(BaseModel):
    enabled: bool = False
    url: str = Field(default="http://localhost:9696", min_length=1)
    api_key: str | None = None
    timeout_seconds: int = Field(default=60, ge=1, le=600)

    @field_validator("url")
    @classmethod
    def _normalize_prowlarr_url(cls, value: str) -> str:
        return _clean_url(value)


class TransmissionUpdate(BaseModel):
    enabled: bool = False
    host: str = Field(default="localhost", min_length=1)
    port: int = Field(default=9091, ge=1, le=65535)
    username: str = ""
    password: str | None = None
    https_enabled: bool = True
    path: str = "/transmission/rpc"

    @field_validator("host", "username", "path")
    @classmethod
    def _strip_transmission(cls, value: str) -> str:
        return value.strip()


class SabnzbdUpdate(BaseModel):
    enabled: bool = False
    host: str = Field(default="http://localhost", min_length=1)
    port: int = Field(default=8080, ge=1, le=65535)
    api_key: str | None = None
    base_path: str = "/api"

    @field_validator("host", "base_path")
    @classmethod
    def _strip_sabnzbd(cls, value: str) -> str:
        return value.strip().rstrip("/") if value.strip().startswith("http") else value.strip()


class SmtpUpdate(BaseModel):
    smtp_host: str = ""
    smtp_port: int = Field(default=587, ge=1, le=65535)
    smtp_user: str = ""
    smtp_password: str | None = None
    from_email: str = ""
    use_tls: bool = False

    @field_validator("smtp_host", "smtp_user", "from_email")
    @classmethod
    def _strip_smtp(cls, value: str) -> str:
        return value.strip()


class EmailNotificationsUpdate(BaseModel):
    enabled: bool = False
    emails: list[str] = []

    @field_validator("emails")
    @classmethod
    def _clean_emails(cls, value: list[str]) -> list[str]:
        return _clean_list(value)


class GotifyUpdate(BaseModel):
    enabled: bool = False
    url: str = ""
    api_key: str | None = None

    @field_validator("url")
    @classmethod
    def _strip_gotify_url(cls, value: str) -> str:
        return _clean_url(value)


class NtfyUpdate(BaseModel):
    enabled: bool = False
    url: str = ""

    @field_validator("url")
    @classmethod
    def _strip_ntfy_url(cls, value: str) -> str:
        return _clean_url(value)


class PushoverUpdate(BaseModel):
    enabled: bool = False
    api_key: str | None = None
    user: str | None = None


class TitleScoringRuleUpdate(BaseModel):
    name: str = Field(min_length=1)
    keywords: list[str] = []
    score_modifier: int = 0
    negate: bool = False

    @field_validator("name", mode="before")
    @classmethod
    def _strip_name(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("keywords")
    @classmethod
    def _clean_keywords(cls, value: list[str]) -> list[str]:
        return _clean_list(value)


class FlagScoringRuleUpdate(BaseModel):
    name: str = Field(min_length=1)
    flags: list[str] = []
    score_modifier: int = 0
    negate: bool = False

    @field_validator("name", mode="before")
    @classmethod
    def _strip_flag_name(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("flags")
    @classmethod
    def _clean_flags(cls, value: list[str]) -> list[str]:
        return _clean_list(value)


class ScoringRuleSetUpdate(BaseModel):
    name: str = Field(min_length=1)
    libraries: list[str] = []
    rule_names: list[str] = []

    @field_validator("name", mode="before")
    @classmethod
    def _strip_set_name(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value

    @field_validator("libraries", "rule_names")
    @classmethod
    def _clean_set_lists(cls, value: list[str]) -> list[str]:
        return _clean_list(value)


class ScoringRulesUpdate(BaseModel):
    title_scoring_rules: list[TitleScoringRuleUpdate] = []
    indexer_flag_scoring_rules: list[FlagScoringRuleUpdate] = []
    scoring_rule_sets: list[ScoringRuleSetUpdate] = []


class LibraryUpdate(BaseModel):
    name: str = Field(min_length=1)
    path: str = Field(min_length=1)

    @field_validator("name", "path")
    @classmethod
    def _strip_library(cls, value: str) -> str:
        return value.strip()


class LibrariesUpdate(BaseModel):
    tv_libraries: list[LibraryUpdate] = []
    movie_libraries: list[LibraryUpdate] = []


class AuthUpdate(BaseModel):
    registration_enabled: bool = False
    email_password_resets: bool = False
    forgot_password_enabled: bool = True
    oidc_enabled: bool = False
    oidc_client_id: str = ""
    oidc_client_secret: str | None = None
    oidc_configuration_endpoint: str = ""
    oidc_name: str = "OAuth2"

    @field_validator("oidc_client_id", "oidc_configuration_endpoint", "oidc_name")
    @classmethod
    def _strip_oidc(cls, value: str) -> str:
        return value.strip().rstrip("/") if value.strip().startswith("http") else value.strip()


class ConnectionTestResult(BaseModel):
    ok: bool
    message: str


# ---------------------------------------------------------------------------
# TOML section editor (preserves everything except the keys we touch)
# ---------------------------------------------------------------------------


def _toml_value(value: bool | int | float | str | list[str]) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, list):
        return "[" + ", ".join(json.dumps(item) for item in value) + "]"
    return json.dumps(value)


def _upsert_section(text: str, section: str, values: dict[str, object]) -> str:
    lines = text.splitlines()
    header = f"[{section}]"
    start = next(
        (i for i, line in enumerate(lines) if line.strip() == header), None
    )
    rendered = {key: f"{key} = {_toml_value(value)}" for key, value in values.items()}  # type: ignore[arg-type]

    if start is None:
        if lines and lines[-1].strip():
            lines.append("")
        lines.append(header)
        lines.extend(rendered.values())
        return "\n".join(lines) + "\n"

    end = next(
        (
            i
            for i in range(start + 1, len(lines))
            if lines[i].strip().startswith("[") and lines[i].strip().endswith("]")
        ),
        len(lines),
    )
    remaining = set(rendered)
    for i in range(start + 1, end):
        match = re.match(r"\s*([A-Za-z0-9_]+)\s*=", lines[i])
        if match and match.group(1) in rendered:
            lines[i] = rendered[match.group(1)]
            remaining.discard(match.group(1))
    for key in remaining:  # dict preserves insertion order
        lines.insert(end, rendered[key])
        end += 1
    return "\n".join(lines) + "\n"


def _write_validated(updated: str, label: str) -> None:
    """Write config.toml atomically, rolling back if the result is invalid."""
    path = Path(config_path)
    original = path.read_text(encoding="utf-8")

    fd, tmp_name = tempfile.mkstemp(
        dir=str(path.parent), prefix=".config-", suffix=".toml.tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as tmp:
            tmp.write(updated)
        os.replace(tmp_name, path)
        try:
            os.chmod(path, 0o600)  # config contains secrets
        except OSError:
            pass
    except BaseException:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise

    try:
        MediaManagerConfig()  # re-read + validate the merged config
    except Exception as exc:
        log.exception("Persisted config failed validation, rolling back")
        path.write_text(original, encoding="utf-8")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Configuration rejected and rolled back: {exc}",
        ) from exc
    log.info("Admin updated %s in %s", label, path)


def _persist(section: str, values: dict[str, object]) -> None:
    text = Path(config_path).read_text(encoding="utf-8")
    _write_validated(_upsert_section(text, section, values), f"[{section}]")


def _persist_sections(sections: list[tuple[str, dict[str, object]]]) -> None:
    text = Path(config_path).read_text(encoding="utf-8")
    for section, values in sections:
        text = _upsert_section(text, section, values)
    _write_validated(text, ", ".join(f"[{s}]" for s, _ in sections))


def _replace_array_tables(
    text: str, header: str, entries: list[dict[str, object]]
) -> str:
    """Replace every [[header]] block with new ones, preserving the rest."""
    kept: list[str] = []
    insert_at: int | None = None
    skipping = False
    for line in text.splitlines():
        stripped = line.strip()
        if stripped == f"[[{header}]]":
            if insert_at is None:
                insert_at = len(kept)
            skipping = True
            continue
        if skipping:
            if stripped.startswith("[") and stripped.endswith("]"):
                skipping = False
                kept.append(line)
            continue
        kept.append(line)

    blocks: list[str] = []
    for entry in entries:
        blocks.append(f"[[{header}]]")
        blocks.extend(
            f"{key} = {_toml_value(value)}" for key, value in entry.items()  # type: ignore[arg-type]
        )
        blocks.append("")

    if insert_at is None:
        insert_at = next(
            (i for i, line in enumerate(kept) if line.strip() == "[metadata]"),
            len(kept),
        )
    kept[insert_at:insert_at] = blocks
    return "\n".join(kept).rstrip() + "\n"


def _persist_arrays(arrays: list[tuple[str, list[dict[str, object]]]]) -> None:
    text = Path(config_path).read_text(encoding="utf-8")
    for header, entries in arrays:
        text = _replace_array_tables(text, header, entries)
    _write_validated(text, ", ".join(f"[[{h}]]" for h, _ in arrays))


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _public_config(cfg: MediaManagerConfig) -> IntegrationsPublic:
    qb = cfg.torrents.qbittorrent
    jk = cfg.indexers.jackett
    pw = cfg.indexers.prowlarr
    tr = cfg.torrents.transmission
    sab = cfg.torrents.sabnzbd
    n = cfg.notifications
    return IntegrationsPublic(
        qbittorrent=QbittorrentPublic(
            enabled=qb.enabled,
            host=qb.host,
            port=qb.port,
            username=qb.username,
            password_set=bool(qb.password),
            category_name=qb.category_name,
            category_save_path=qb.category_save_path,
        ),
        jackett=JackettPublic(
            enabled=jk.enabled,
            url=jk.url,
            api_key_set=bool(jk.api_key),
            indexers=list(jk.indexers),
            timeout_seconds=jk.timeout_seconds,
        ),
        prowlarr=ProwlarrPublic(
            enabled=pw.enabled,
            url=pw.url,
            api_key_set=bool(pw.api_key),
            timeout_seconds=pw.timeout_seconds,
        ),
        transmission=TransmissionPublic(
            enabled=tr.enabled,
            host=tr.host,
            port=tr.port,
            username=tr.username,
            password_set=bool(tr.password),
            https_enabled=tr.https_enabled,
            path=tr.path,
        ),
        sabnzbd=SabnzbdPublic(
            enabled=sab.enabled,
            host=sab.host,
            port=sab.port,
            api_key_set=bool(sab.api_key),
            base_path=sab.base_path,
        ),
        notifications=NotificationsPublic(
            smtp_config=SmtpPublic(
                smtp_host=n.smtp_config.smtp_host,
                smtp_port=n.smtp_config.smtp_port,
                smtp_user=n.smtp_config.smtp_user,
                smtp_password_set=bool(n.smtp_config.smtp_password),
                from_email=n.smtp_config.from_email,
                use_tls=n.smtp_config.use_tls,
            ),
            email_notifications=EmailNotificationsPublic(
                enabled=n.email_notifications.enabled,
                emails=list(n.email_notifications.emails),
            ),
            gotify=GotifyPublic(
                enabled=n.gotify.enabled,
                url=n.gotify.url or "",
                api_key_set=bool(n.gotify.api_key),
            ),
            ntfy=NtfyPublic(enabled=n.ntfy.enabled, url=n.ntfy.url or ""),
            pushover=PushoverPublic(
                enabled=n.pushover.enabled,
                api_key_set=bool(n.pushover.api_key),
                user_set=bool(n.pushover.user),
            ),
        ),
        scoring_rules=ScoringRulesPublic(
            title_scoring_rules=[
                TitleScoringRulePublic(
                    name=r.name,
                    keywords=list(r.keywords),
                    score_modifier=r.score_modifier,
                    negate=r.negate,
                )
                for r in cfg.indexers.title_scoring_rules
            ],
            indexer_flag_scoring_rules=[
                FlagScoringRulePublic(
                    name=r.name,
                    flags=list(r.flags),
                    score_modifier=r.score_modifier,
                    negate=r.negate,
                )
                for r in cfg.indexers.indexer_flag_scoring_rules
            ],
            scoring_rule_sets=[
                ScoringRuleSetPublic(
                    name=s.name,
                    libraries=list(s.libraries),
                    rule_names=list(s.rule_names),
                )
                for s in cfg.indexers.scoring_rule_sets
            ],
        ),
        libraries=LibrariesPublic(
            tv_libraries=[
                LibraryPublic(name=lib.name, path=str(lib.path))
                for lib in cfg.misc.tv_libraries
            ],
            movie_libraries=[
                LibraryPublic(name=lib.name, path=str(lib.path))
                for lib in cfg.misc.movie_libraries
            ],
        ),
        auth=AuthPublic(
            registration_enabled=cfg.auth.registration_enabled,
            email_password_resets=cfg.auth.email_password_resets,
            forgot_password_enabled=cfg.auth.forgot_password_enabled,
            oidc_enabled=cfg.auth.openid_connect.enabled,
            oidc_client_id=cfg.auth.openid_connect.client_id,
            oidc_client_secret_set=bool(cfg.auth.openid_connect.client_secret),
            oidc_configuration_endpoint=cfg.auth.openid_connect.configuration_endpoint,
            oidc_name=cfg.auth.openid_connect.name,
        ),
        appearance=current_appearance(),
    )


def _effective_qbittorrent(payload: QbittorrentUpdate) -> QbittorrentConfig:
    stored = MediaManagerConfig().torrents.qbittorrent
    return QbittorrentConfig(
        enabled=payload.enabled,
        host=payload.host,
        port=payload.port,
        username=payload.username,
        password=payload.password if payload.password else stored.password,
        category_name=payload.category_name,
        category_save_path=payload.category_save_path,
    )


def _effective_jackett(payload: JackettUpdate) -> JackettConfig:
    stored = MediaManagerConfig().indexers.jackett
    return JackettConfig(
        enabled=payload.enabled,
        url=payload.url,
        api_key=payload.api_key if payload.api_key else stored.api_key,
        indexers=list(payload.indexers),
        timeout_seconds=payload.timeout_seconds,
    )


def _test_qbittorrent(cfg: QbittorrentConfig) -> ConnectionTestResult:
    import qbittorrentapi

    client = qbittorrentapi.Client(
        host=cfg.host,
        port=cfg.port,
        username=cfg.username,
        password=cfg.password,
    )
    try:
        client.auth_log_in()
        version = client.app_version()
        return ConnectionTestResult(
            ok=True, message=f"Connected to qBittorrent {version}."
        )
    except Exception as exc:  # noqa: BLE001 - surface any client/connection error
        return ConnectionTestResult(ok=False, message=f"Connection failed: {str(exc)[:240]}")
    finally:
        try:
            client.auth_log_out()
        except Exception:  # noqa: BLE001, S110 - best-effort logout
            pass


def _test_jackett(cfg: JackettConfig) -> ConnectionTestResult:
    indexer = (cfg.indexers or ["all"])[0]
    url = f"{cfg.url.rstrip('/')}/api/v2.0/indexers/{indexer}/results/torznab/api"
    try:
        response = requests.get(
            url,
            params={"apikey": cfg.api_key, "t": "caps"},
            timeout=min(cfg.timeout_seconds, 15),
        )
    except requests.RequestException as exc:
        return ConnectionTestResult(ok=False, message=f"Connection failed: {str(exc)[:240]}")
    if response.status_code == 200:
        return ConnectionTestResult(
            ok=True,
            message=f"Jackett reachable (indexer '{indexer}' capabilities OK).",
        )
    return ConnectionTestResult(
        ok=False,
        message=f"Jackett returned HTTP {response.status_code} for indexer '{indexer}'.",
    )


def _effective_prowlarr(payload: ProwlarrUpdate) -> ProwlarrConfig:
    stored = MediaManagerConfig().indexers.prowlarr
    return ProwlarrConfig(
        enabled=payload.enabled,
        url=payload.url,
        api_key=payload.api_key if payload.api_key else stored.api_key,
        timeout_seconds=payload.timeout_seconds,
    )


def _effective_transmission(payload: TransmissionUpdate) -> TransmissionConfig:
    stored = MediaManagerConfig().torrents.transmission
    return TransmissionConfig(
        enabled=payload.enabled,
        host=payload.host,
        port=payload.port,
        username=payload.username,
        password=payload.password if payload.password else stored.password,
        https_enabled=payload.https_enabled,
        path=payload.path,
    )


def _effective_sabnzbd(payload: SabnzbdUpdate) -> SabnzbdConfig:
    stored = MediaManagerConfig().torrents.sabnzbd
    return SabnzbdConfig(
        enabled=payload.enabled,
        host=payload.host,
        port=payload.port,
        api_key=payload.api_key if payload.api_key else stored.api_key,
        base_path=payload.base_path,
    )


def _effective_smtp(payload: SmtpUpdate) -> EmailConfig:
    stored = MediaManagerConfig().notifications.smtp_config
    return EmailConfig(
        smtp_host=payload.smtp_host,
        smtp_port=payload.smtp_port,
        smtp_user=payload.smtp_user,
        smtp_password=payload.smtp_password if payload.smtp_password else stored.smtp_password,
        from_email=payload.from_email,
        use_tls=payload.use_tls,
    )


def _effective_gotify(payload: GotifyUpdate) -> GotifyConfig:
    stored = MediaManagerConfig().notifications.gotify
    return GotifyConfig(
        enabled=payload.enabled,
        url=payload.url or None,
        api_key=payload.api_key if payload.api_key else stored.api_key,
    )


def _effective_pushover(payload: PushoverUpdate) -> PushoverConfig:
    stored = MediaManagerConfig().notifications.pushover
    return PushoverConfig(
        enabled=payload.enabled,
        api_key=payload.api_key if payload.api_key else stored.api_key,
        user=payload.user if payload.user else stored.user,
    )


def _test_prowlarr(cfg: ProwlarrConfig) -> ConnectionTestResult:
    try:
        response = requests.get(
            f"{cfg.url.rstrip('/')}/api/v1/health",
            headers={"X-Api-Key": cfg.api_key},
            timeout=min(cfg.timeout_seconds, 15),
        )
    except requests.RequestException as exc:
        return ConnectionTestResult(
            ok=False, message=f"Connection failed: {str(exc)[:240]}"
        )
    if response.status_code == 200:
        return ConnectionTestResult(ok=True, message="Connected to Prowlarr.")
    return ConnectionTestResult(
        ok=False, message=f"Prowlarr returned HTTP {response.status_code}."
    )


def _test_transmission(cfg: TransmissionConfig) -> ConnectionTestResult:
    import transmission_rpc

    try:
        client = transmission_rpc.Client(
            host=cfg.host,
            port=cfg.port,
            username=cfg.username,
            password=cfg.password,
            protocol="https" if cfg.https_enabled else "http",
            path=cfg.path,
        )
        client.session_stats()
        return ConnectionTestResult(ok=True, message="Connected to Transmission.")
    except Exception as exc:  # noqa: BLE001 - surface any client/connection error
        return ConnectionTestResult(
            ok=False, message=f"Connection failed: {str(exc)[:240]}"
        )


def _test_sabnzbd(cfg: SabnzbdConfig) -> ConnectionTestResult:
    import sabnzbd_api

    try:
        client = sabnzbd_api.SabnzbdClient(
            host=cfg.host, port=str(cfg.port), api_key=cfg.api_key
        )
        client._base_url = f"{cfg.host.rstrip('/')}:{cfg.port}{cfg.base_path}"  # noqa: SLF001 - mirrors the app's own client setup
        version = client.version()
        return ConnectionTestResult(
            ok=True, message=f"Connected to SABnzbd {version}."
        )
    except Exception as exc:  # noqa: BLE001
        return ConnectionTestResult(
            ok=False, message=f"Connection failed: {str(exc)[:240]}"
        )


def _test_smtp(cfg: EmailConfig) -> ConnectionTestResult:
    import smtplib
    from email.mime.text import MIMEText

    recipients = MediaManagerConfig().notifications.email_notifications.emails
    addressee = cfg.from_email or (recipients[0] if recipients else "")
    if not cfg.smtp_host or not addressee:
        return ConnectionTestResult(
            ok=False,
            message="Set the SMTP host and a From/recipient address first.",
        )
    try:
        message = MIMEText("MediaManager test email — SMTP settings work.")
        message["From"] = cfg.from_email
        message["To"] = addressee
        message["Subject"] = "MediaManager test email"
        with smtplib.SMTP(cfg.smtp_host, cfg.smtp_port, timeout=15) as server:
            if cfg.use_tls:
                server.starttls()
            if cfg.smtp_user:
                server.login(cfg.smtp_user, cfg.smtp_password)
            server.sendmail(cfg.from_email, addressee, message.as_string())
        return ConnectionTestResult(
            ok=True, message=f"Test email sent to {addressee}."
        )
    except Exception as exc:  # noqa: BLE001
        return ConnectionTestResult(
            ok=False, message=f"Connection failed: {str(exc)[:240]}"
        )


def _test_gotify(cfg: GotifyConfig) -> ConnectionTestResult:
    if not cfg.url or not cfg.api_key:
        return ConnectionTestResult(
            ok=False, message="Set the Gotify URL and API key first."
        )
    try:
        response = requests.post(
            f"{cfg.url.rstrip('/')}/message?token={cfg.api_key}",
            json={"message": "MediaManager test notification.", "title": "MediaManager"},
            timeout=15,
        )
    except requests.RequestException as exc:
        return ConnectionTestResult(
            ok=False, message=f"Connection failed: {str(exc)[:240]}"
        )
    if 200 <= response.status_code < 300:
        return ConnectionTestResult(ok=True, message="Test notification sent to Gotify.")
    return ConnectionTestResult(
        ok=False, message=f"Gotify returned HTTP {response.status_code}."
    )


def _test_ntfy(cfg: NtfyConfig) -> ConnectionTestResult:
    if not cfg.url:
        return ConnectionTestResult(ok=False, message="Set the Ntfy URL first.")
    try:
        response = requests.post(
            cfg.url,
            data=b"MediaManager test notification.",
            headers={"Title": "MediaManager"},
            timeout=15,
        )
    except requests.RequestException as exc:
        return ConnectionTestResult(
            ok=False, message=f"Connection failed: {str(exc)[:240]}"
        )
    if 200 <= response.status_code < 300:
        return ConnectionTestResult(ok=True, message="Test notification sent to Ntfy.")
    return ConnectionTestResult(
        ok=False, message=f"Ntfy returned HTTP {response.status_code}."
    )


def _test_pushover(cfg: PushoverConfig) -> ConnectionTestResult:
    if not cfg.api_key or not cfg.user:
        return ConnectionTestResult(
            ok=False, message="Set the Pushover API key and user key first."
        )
    try:
        response = requests.post(
            "https://api.pushover.net/1/messages.json",
            params={
                "token": cfg.api_key,
                "user": cfg.user,
                "message": "MediaManager test notification.",
                "title": "MediaManager",
            },
            timeout=15,
        )
    except requests.RequestException as exc:
        return ConnectionTestResult(
            ok=False, message=f"Connection failed: {str(exc)[:240]}"
        )
    if 200 <= response.status_code < 300:
        return ConnectionTestResult(
            ok=True, message="Test notification sent to Pushover."
        )
    return ConnectionTestResult(
        ok=False, message=f"Pushover returned HTTP {response.status_code}."
    )


async def _audit(session: AsyncSession | None, user: Any, action: str, detail: str = "") -> None:
    if session is None:
        return
    try:
        session.add(AuditLog(user_id=getattr(user, "id", None), user_email=getattr(user, "email", "") or "", action=action, detail=detail[:1000]))
        await session.commit()
    except Exception:  # noqa: BLE001, S110 - auditing must never break saves
        pass


async def _run_test(func, cfg, timeout: int = 20) -> ConnectionTestResult:
    try:
        return await asyncio.wait_for(asyncio.to_thread(func, cfg), timeout=timeout)
    except TimeoutError:
        return ConnectionTestResult(
            ok=False, message=f"Connection timed out after {timeout}s."
        )


# ---------------------------------------------------------------------------
# Endpoints (superuser only)
# ---------------------------------------------------------------------------


@router.get(
    "/integrations",
    response_model=IntegrationsPublic,
    dependencies=[Depends(current_superuser)],
)
async def get_integrations_config() -> IntegrationsPublic:
    return _public_config(MediaManagerConfig())


@router.put(
    "/qbittorrent",
    response_model=IntegrationsPublic,
    dependencies=[Depends(current_superuser)],
)
async def update_qbittorrent_config(payload: QbittorrentUpdate, user: Any = Depends(current_superuser), session: AsyncSession = Depends(get_async_session)) -> IntegrationsPublic:
    effective = _effective_qbittorrent(payload)
    _persist(
        "torrents.qbittorrent",
        {
            "enabled": effective.enabled,
            "host": effective.host,
            "port": effective.port,
            "username": effective.username,
            "password": effective.password,
            "category_name": effective.category_name,
            "category_save_path": effective.category_save_path,
        },
    )
    await _audit(session, user, "qbittorrent.update", f'enabled={payload.enabled} {payload.host}:{payload.port}')
    return _public_config(MediaManagerConfig())


@router.put(
    "/jackett",
    response_model=IntegrationsPublic,
    dependencies=[Depends(current_superuser)],
)
async def update_jackett_config(payload: JackettUpdate, user: Any = Depends(current_superuser), session: AsyncSession = Depends(get_async_session)) -> IntegrationsPublic:
    effective = _effective_jackett(payload)
    _persist(
        "indexers.jackett",
        {
            "enabled": effective.enabled,
            "url": effective.url,
            "api_key": effective.api_key,
            "indexers": list(effective.indexers),
            "timeout_seconds": effective.timeout_seconds,
        },
    )
    await _audit(session, user, "jackett.update", f'enabled={payload.enabled} {payload.url}')
    return _public_config(MediaManagerConfig())


@router.post(
    "/qbittorrent/test",
    response_model=ConnectionTestResult,
    dependencies=[Depends(current_superuser)],
)
async def test_qbittorrent_connection(
    payload: QbittorrentUpdate,
) -> ConnectionTestResult:
    effective = _effective_qbittorrent(payload)
    try:
        return await asyncio.wait_for(
            asyncio.to_thread(_test_qbittorrent, effective), timeout=15
        )
    except TimeoutError:
        return ConnectionTestResult(
            ok=False, message="Connection timed out after 15s."
        )


@router.post(
    "/jackett/test",
    response_model=ConnectionTestResult,
    dependencies=[Depends(current_superuser)],
)
async def test_jackett_connection(payload: JackettUpdate) -> ConnectionTestResult:
    effective = _effective_jackett(payload)
    try:
        return await asyncio.wait_for(
            asyncio.to_thread(_test_jackett, effective), timeout=20
        )
    except TimeoutError:
        return ConnectionTestResult(
            ok=False, message="Connection timed out after 20s."
        )


@router.put(
    "/prowlarr",
    response_model=IntegrationsPublic,
    dependencies=[Depends(current_superuser)],
)
async def update_prowlarr_config(payload: ProwlarrUpdate, user: Any = Depends(current_superuser), session: AsyncSession = Depends(get_async_session)) -> IntegrationsPublic:
    effective = _effective_prowlarr(payload)
    _persist(
        "indexers.prowlarr",
        {
            "enabled": effective.enabled,
            "url": effective.url,
            "api_key": effective.api_key,
            "timeout_seconds": effective.timeout_seconds,
        },
    )
    await _audit(session, user, "prowlarr.update", f'enabled={payload.enabled} {payload.url}')
    return _public_config(MediaManagerConfig())


@router.post(
    "/prowlarr/test",
    response_model=ConnectionTestResult,
    dependencies=[Depends(current_superuser)],
)
async def test_prowlarr_connection(payload: ProwlarrUpdate) -> ConnectionTestResult:
    return await _run_test(_test_prowlarr, _effective_prowlarr(payload))


@router.put(
    "/transmission",
    response_model=IntegrationsPublic,
    dependencies=[Depends(current_superuser)],
)
async def update_transmission_config(
    payload: TransmissionUpdate,
    user: Any = Depends(current_superuser),
    session: AsyncSession = Depends(get_async_session),
) -> IntegrationsPublic:
    effective = _effective_transmission(payload)
    _persist(
        "torrents.transmission",
        {
            "enabled": effective.enabled,
            "host": effective.host,
            "port": effective.port,
            "username": effective.username,
            "password": effective.password,
            "https_enabled": effective.https_enabled,
            "path": effective.path,
        },
    )
    await _audit(session, user, "transmission.update", f'enabled={payload.enabled} {payload.host}:{payload.port}')
    return _public_config(MediaManagerConfig())


@router.post(
    "/transmission/test",
    response_model=ConnectionTestResult,
    dependencies=[Depends(current_superuser)],
)
async def test_transmission_connection(
    payload: TransmissionUpdate,
) -> ConnectionTestResult:
    return await _run_test(_test_transmission, _effective_transmission(payload))


@router.put(
    "/sabnzbd",
    response_model=IntegrationsPublic,
    dependencies=[Depends(current_superuser)],
)
async def update_sabnzbd_config(payload: SabnzbdUpdate, user: Any = Depends(current_superuser), session: AsyncSession = Depends(get_async_session)) -> IntegrationsPublic:
    effective = _effective_sabnzbd(payload)
    _persist(
        "torrents.sabnzbd",
        {
            "enabled": effective.enabled,
            "host": effective.host,
            "port": effective.port,
            "api_key": effective.api_key,
            "base_path": effective.base_path,
        },
    )
    await _audit(session, user, "sabnzbd.update", f'enabled={payload.enabled} {payload.host}:{payload.port}')
    return _public_config(MediaManagerConfig())


@router.post(
    "/sabnzbd/test",
    response_model=ConnectionTestResult,
    dependencies=[Depends(current_superuser)],
)
async def test_sabnzbd_connection(payload: SabnzbdUpdate) -> ConnectionTestResult:
    return await _run_test(_test_sabnzbd, _effective_sabnzbd(payload), timeout=10)


@router.put(
    "/notifications/smtp",
    response_model=IntegrationsPublic,
    dependencies=[Depends(current_superuser)],
)
async def update_smtp_config(payload: SmtpUpdate, user: Any = Depends(current_superuser), session: AsyncSession = Depends(get_async_session)) -> IntegrationsPublic:
    effective = _effective_smtp(payload)
    _persist(
        "notifications.smtp_config",
        {
            "smtp_host": effective.smtp_host,
            "smtp_port": effective.smtp_port,
            "smtp_user": effective.smtp_user,
            "smtp_password": effective.smtp_password,
            "from_email": effective.from_email,
            "use_tls": effective.use_tls,
        },
    )
    await _audit(session, user, "notifications.smtp.update", f'{payload.smtp_host}:{payload.smtp_port}')
    return _public_config(MediaManagerConfig())


@router.post(
    "/notifications/smtp/test",
    response_model=ConnectionTestResult,
    dependencies=[Depends(current_superuser)],
)
async def test_smtp_connection(payload: SmtpUpdate) -> ConnectionTestResult:
    return await _run_test(_test_smtp, _effective_smtp(payload))


@router.put(
    "/notifications/email",
    response_model=IntegrationsPublic,
    dependencies=[Depends(current_superuser)],
)
async def update_email_notifications_config(
    payload: EmailNotificationsUpdate,
    user: Any = Depends(current_superuser),
    session: AsyncSession = Depends(get_async_session),
) -> IntegrationsPublic:
    _persist(
        "notifications.email_notifications",
        {"enabled": payload.enabled, "emails": _clean_list(payload.emails)},
    )
    await _audit(session, user, "notifications.email.update", f'enabled={payload.enabled} recipients={len(payload.emails)}')
    return _public_config(MediaManagerConfig())


@router.put(
    "/notifications/gotify",
    response_model=IntegrationsPublic,
    dependencies=[Depends(current_superuser)],
)
async def update_gotify_config(payload: GotifyUpdate, user: Any = Depends(current_superuser), session: AsyncSession = Depends(get_async_session)) -> IntegrationsPublic:
    effective = _effective_gotify(payload)
    _persist(
        "notifications.gotify",
        {
            "enabled": effective.enabled,
            "url": effective.url or "",
            "api_key": effective.api_key or "",
        },
    )
    await _audit(session, user, "notifications.gotify.update", f'enabled={payload.enabled} {payload.url}')
    return _public_config(MediaManagerConfig())


@router.post(
    "/notifications/gotify/test",
    response_model=ConnectionTestResult,
    dependencies=[Depends(current_superuser)],
)
async def test_gotify_connection(payload: GotifyUpdate) -> ConnectionTestResult:
    return await _run_test(_test_gotify, _effective_gotify(payload))


@router.put(
    "/notifications/ntfy",
    response_model=IntegrationsPublic,
    dependencies=[Depends(current_superuser)],
)
async def update_ntfy_config(payload: NtfyUpdate, user: Any = Depends(current_superuser), session: AsyncSession = Depends(get_async_session)) -> IntegrationsPublic:
    _persist(
        "notifications.ntfy",
        {"enabled": payload.enabled, "url": payload.url},
    )
    await _audit(session, user, "notifications.ntfy.update", f'enabled={payload.enabled} {payload.url}')
    return _public_config(MediaManagerConfig())


@router.post(
    "/notifications/ntfy/test",
    response_model=ConnectionTestResult,
    dependencies=[Depends(current_superuser)],
)
async def test_ntfy_connection(payload: NtfyUpdate) -> ConnectionTestResult:
    return await _run_test(
        _test_ntfy, NtfyConfig(enabled=payload.enabled, url=payload.url or None)
    )


@router.put(
    "/notifications/pushover",
    response_model=IntegrationsPublic,
    dependencies=[Depends(current_superuser)],
)
async def update_pushover_config(payload: PushoverUpdate, user: Any = Depends(current_superuser), session: AsyncSession = Depends(get_async_session)) -> IntegrationsPublic:
    effective = _effective_pushover(payload)
    _persist(
        "notifications.pushover",
        {
            "enabled": effective.enabled,
            "api_key": effective.api_key or "",
            "user": effective.user or "",
        },
    )
    await _audit(session, user, "notifications.pushover.update", f'enabled={payload.enabled}')
    return _public_config(MediaManagerConfig())


@router.post(
    "/notifications/pushover/test",
    response_model=ConnectionTestResult,
    dependencies=[Depends(current_superuser)],
)
async def test_pushover_connection(payload: PushoverUpdate) -> ConnectionTestResult:
    return await _run_test(_test_pushover, _effective_pushover(payload))


@router.put(
    "/scoring-rules",
    response_model=IntegrationsPublic,
    dependencies=[Depends(current_superuser)],
)
async def update_scoring_rules(payload: ScoringRulesUpdate, user: Any = Depends(current_superuser), session: AsyncSession = Depends(get_async_session)) -> IntegrationsPublic:
    _persist_arrays(
        [
            (
                "indexers.title_scoring_rules",
                [
                    {
                        "name": r.name,
                        "keywords": list(r.keywords),
                        "score_modifier": r.score_modifier,
                        "negate": r.negate,
                    }
                    for r in payload.title_scoring_rules
                ],
            ),
            (
                "indexers.indexer_flag_scoring_rules",
                [
                    {
                        "name": r.name,
                        "flags": list(r.flags),
                        "score_modifier": r.score_modifier,
                        "negate": r.negate,
                    }
                    for r in payload.indexer_flag_scoring_rules
                ],
            ),
            (
                "indexers.scoring_rule_sets",
                [
                    {
                        "name": r.name,
                        "libraries": list(r.libraries),
                        "rule_names": list(r.rule_names),
                    }
                    for r in payload.scoring_rule_sets
                ],
            ),
        ]
    )
    await _audit(session, user, "scoring_rules.update", f'title={len(payload.title_scoring_rules)} flags={len(payload.indexer_flag_scoring_rules)} sets={len(payload.scoring_rule_sets)}')
    return _public_config(MediaManagerConfig())


@router.put(
    "/libraries",
    response_model=IntegrationsPublic,
    dependencies=[Depends(current_superuser)],
)
async def update_libraries(payload: LibrariesUpdate, user: Any = Depends(current_superuser), session: AsyncSession = Depends(get_async_session)) -> IntegrationsPublic:
    _persist_arrays(
        [
            (
                "misc.tv_libraries",
                [{"name": lib.name, "path": lib.path} for lib in payload.tv_libraries],
            ),
            (
                "misc.movie_libraries",
                [
                    {"name": lib.name, "path": lib.path}
                    for lib in payload.movie_libraries
                ],
            ),
        ]
    )
    await _audit(session, user, "libraries.update", f'tv={len(payload.tv_libraries)} movies={len(payload.movie_libraries)}')
    return _public_config(MediaManagerConfig())


@router.put(
    "/auth",
    response_model=IntegrationsPublic,
    dependencies=[Depends(current_superuser)],
)
async def update_auth_config(payload: AuthUpdate, user: Any = Depends(current_superuser), session: AsyncSession = Depends(get_async_session)) -> IntegrationsPublic:
    cfg = MediaManagerConfig()
    client_secret = (
        payload.oidc_client_secret
        if payload.oidc_client_secret
        else cfg.auth.openid_connect.client_secret
    )
    _persist_sections(
        [
            (
                "auth",
                {
                    "registration_enabled": payload.registration_enabled,
                    "email_password_resets": payload.email_password_resets,
                    "forgot_password_enabled": payload.forgot_password_enabled,
                },
            ),
            (
                "auth.openid_connect",
                {
                    "enabled": payload.oidc_enabled,
                    "client_id": payload.oidc_client_id,
                    "client_secret": client_secret,
                    "configuration_endpoint": payload.oidc_configuration_endpoint,
                    "name": payload.oidc_name,
                },
            ),
        ]
    )
    # Apply the registration toggle to the already-running app instance too
    # (main.config is captured at startup); OIDC router changes need a restart.
    try:
        import media_manager.main as main_module

        main_module.config.auth.registration_enabled = payload.registration_enabled
        main_module.config.auth.email_password_resets = payload.email_password_resets
        main_module.config.auth.forgot_password_enabled = payload.forgot_password_enabled
    except Exception:  # noqa: BLE001, S110 - best effort, file already persisted
        pass
    await _audit(
        session,
        user,
        "auth.update",
        f"registration={payload.registration_enabled} forgot={payload.forgot_password_enabled} oidc={payload.oidc_enabled}",
    )
    return _public_config(MediaManagerConfig())


@router.put(
    "/appearance",
    response_model=IntegrationsPublic,
    dependencies=[Depends(current_superuser)],
)
async def update_appearance_config(
    payload: AppearanceUpdate,
    user: Any = Depends(current_superuser),
    session: AsyncSession = Depends(get_async_session),
) -> IntegrationsPublic:
    _persist(
        "appearance",
        {
            "preset": payload.preset,
            "accent": payload.accent,
            "radius": round(float(payload.radius), 2),
        },
    )
    await _audit(
        session,
        user,
        "appearance.update",
        f"preset={payload.preset} accent={payload.accent or 'preset'} radius={payload.radius}",
    )
    return _public_config(MediaManagerConfig())


# ---------------------------------------------------------------------------
# Health, audit log, backups, download-folder listing
# ---------------------------------------------------------------------------


class HealthCheckPublic(BaseModel):
    name: str
    enabled: bool
    status: str  # ok | error | disabled
    message: str = ""


class HealthPublic(BaseModel):
    checks: list[HealthCheckPublic]


class AuditPublic(BaseModel):
    id: Any
    user_email: str
    action: str
    detail: str
    created_at: Any = None


class ConfigImportRequest(BaseModel):
    content: str


class DownloadFolderFile(BaseModel):
    name: str
    path: str
    size: int


class DownloadFolderFilesPublic(BaseModel):
    directory: str
    files: list[DownloadFolderFile]


_health_cache: dict[str, Any] = {"at": 0.0, "result": None}


@router.get(
    "/health",
    response_model=HealthPublic,
    dependencies=[Depends(current_superuser)],
)
async def integrations_health(
    session: AsyncSession = Depends(get_async_session),
) -> HealthPublic:
    cached = _health_cache.get("result")
    if cached is not None and time.time() - _health_cache["at"] < 30:
        return cached

    cfg = MediaManagerConfig()

    async def probe(name: str, enabled: bool, coro) -> HealthCheckPublic:
        if not enabled:
            return HealthCheckPublic(name=name, enabled=False, status="disabled")
        result = await coro
        return HealthCheckPublic(
            name=name,
            enabled=True,
            status="ok" if result.ok else "error",
            message=result.message,
        )

    try:
        await session.execute(text("SELECT 1"))
        db_check = HealthCheckPublic(name="database", enabled=True, status="ok", message="Connected.")
    except Exception as exc:  # noqa: BLE001
        db_check = HealthCheckPublic(
            name="database", enabled=True, status="error", message=str(exc)[:240]
        )

    checks = await asyncio.gather(
        probe("qbittorrent", cfg.torrents.qbittorrent.enabled,
              _run_test(_test_qbittorrent, cfg.torrents.qbittorrent, timeout=8)),
        probe("jackett", cfg.indexers.jackett.enabled,
              _run_test(_test_jackett, cfg.indexers.jackett, timeout=8)),
        probe("prowlarr", cfg.indexers.prowlarr.enabled,
              _run_test(_test_prowlarr, cfg.indexers.prowlarr, timeout=8)),
        probe("transmission", cfg.torrents.transmission.enabled,
              _run_test(_test_transmission, cfg.torrents.transmission, timeout=8)),
        probe("sabnzbd", cfg.torrents.sabnzbd.enabled,
              _run_test(_test_sabnzbd, cfg.torrents.sabnzbd, timeout=10)),
    )
    result = HealthPublic(checks=[db_check, *checks])
    _health_cache["at"] = time.time()
    _health_cache["result"] = result
    return result


@router.get(
    "/audit",
    response_model=list[AuditPublic],
    dependencies=[Depends(current_superuser)],
)
async def list_audit_log(
    session: AsyncSession = Depends(get_async_session),
) -> list[AuditPublic]:
    from sqlalchemy import select

    rows = (
        await session.execute(
            select(AuditLog).order_by(AuditLog.created_at.desc()).limit(100)
        )
    ).scalars().all()
    return [
        AuditPublic(
            id=str(r.id),
            user_email=r.user_email or "",
            action=r.action,
            detail=r.detail or "",
            created_at=r.created_at.isoformat() if r.created_at else None,
        )
        for r in rows
    ]



@router.get(
    "/backup/database",
    dependencies=[Depends(current_superuser)],
)
async def backup_database() -> StreamingResponse:
    db = MediaManagerConfig().database
    env = {**os.environ, "PGPASSWORD": str(db.password)}
    proc = await asyncio.create_subprocess_exec(
        "pg_dump",
        "-h", str(db.host),
        "-p", str(db.port),
        "-U", str(db.user),
        "-d", str(db.dbname),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env=env,
    )

    async def generate():
        assert proc.stdout is not None
        while True:
            chunk = await proc.stdout.read(65536)
            if not chunk:
                break
            yield chunk
        returncode = await proc.wait()
        if returncode != 0:
            log.error("pg_dump exited with code %s", returncode)

    return StreamingResponse(
        generate(),
        media_type="application/sql",
        headers={"Content-Disposition": "attachment; filename=mediamanager.sql"},
    )


@router.post(
    "/backup/config/import",
    response_model=IntegrationsPublic,
    dependencies=[Depends(current_superuser)],
)
async def import_config(
    payload: ConfigImportRequest,
    user: Any = Depends(current_superuser),
    session: AsyncSession = Depends(get_async_session),
) -> IntegrationsPublic:
    try:
        tomllib.loads(payload.content)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Uploaded file is not valid TOML: {exc}",
        ) from exc
    content = payload.content if payload.content.endswith("\n") else payload.content + "\n"
    _write_validated(content, "config import")
    await _audit(session, user, "config.import", "Restored config.toml from upload")
    return _public_config(MediaManagerConfig())


@router.get(
    "/download-folder-files",
    response_model=DownloadFolderFilesPublic,
    dependencies=[Depends(current_superuser)],
)
async def download_folder_files() -> DownloadFolderFilesPublic:
    root = Path(MediaManagerConfig().misc.torrent_directory)
    files: list[DownloadFolderFile] = []
    if root.exists():
        for dirpath, dirnames, filenames in os.walk(root):
            depth = len(Path(dirpath).relative_to(root).parts) if Path(dirpath) != root else 0
            if depth >= 3:
                dirnames[:] = []
            for filename in filenames:
                if len(files) >= 1000:
                    break
                full = Path(dirpath) / filename
                try:
                    size = full.stat().st_size
                except OSError:
                    continue
                files.append(
                    DownloadFolderFile(
                        name=filename,
                        path=str(full.relative_to(root)),
                        size=size,
                    )
                )
            if len(files) >= 1000:
                break
    files.sort(key=lambda f: f.path.lower())
    return DownloadFolderFilesPublic(directory=str(root), files=files)
