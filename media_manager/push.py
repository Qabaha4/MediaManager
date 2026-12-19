"""Web Push subscriptions (VAPID) for installed-PWA / browser notifications.

VAPID keys are generated once and persisted next to config.toml
(``vapid_keys.json`` in the config directory) so subscriptions survive
restarts. ``send_push_to_all`` is called when a notification is created.
"""

import base64
import json
import logging
from pathlib import Path
from typing import Annotated, Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from media_manager.auth.db import PushSubscription, User
from media_manager.auth.users import current_active_user
from media_manager.config import config_path
from media_manager.database import get_async_session

log = logging.getLogger(__name__)

router = APIRouter()

CurrentActiveUser = Annotated[User, Depends(current_active_user)]
DatabaseSession = Annotated[AsyncSession, Depends(get_async_session)]


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _vapid_keys() -> tuple[str, str] | None:
    """Return (public_b64url, private_pem); generate+persist on first use."""
    key_file = Path(config_path).parent / "vapid_keys.json"
    try:
        if key_file.exists():
            data = json.loads(key_file.read_text(encoding="utf-8"))
            return data["public_key"], data["private_key"]
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric import ec

        private = ec.generate_private_key(ec.SECP256R1())
        private_pem = private.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        ).decode()
        public_bytes = private.public_key().public_bytes(
            serialization.Encoding.X962,
            serialization.PublicFormat.UncompressedPoint,
        )
        public_b64 = _b64url(public_bytes)
        key_file.write_text(
            json.dumps({"public_key": public_b64, "private_key": private_pem}),
            encoding="utf-8",
        )
        try:
            key_file.chmod(0o600)
        except OSError:
            pass
    except Exception:
        log.exception("Failed to load/generate VAPID keys")
        return None
    log.info("Generated VAPID keys at %s", key_file)
    return public_b64, private_pem


class PushConfigPublic(BaseModel):
    configured: bool
    public_key: str | None = None


class SubscribeRequest(BaseModel):
    subscription: dict[str, Any]


class UnsubscribeRequest(BaseModel):
    endpoint: str


@router.get("/config")
async def push_config() -> PushConfigPublic:
    keys = _vapid_keys()
    if keys is None:
        return PushConfigPublic(configured=False)
    return PushConfigPublic(configured=True, public_key=keys[0])


@router.post("/subscribe", status_code=204)
async def subscribe(
    payload: SubscribeRequest,
    user: CurrentActiveUser,
    session: DatabaseSession,
) -> None:
    endpoint = str(payload.subscription.get("endpoint") or "")
    if not endpoint:
        return
    existing = (
        await session.execute(
            select(PushSubscription).where(PushSubscription.endpoint == endpoint)
        )
    ).scalar_one_or_none()
    if existing is None:
        session.add(
            PushSubscription(
                user_id=user.id,
                endpoint=endpoint,
                subscription=dict(payload.subscription),
            )
        )
    elif existing.user_id != user.id:
        from fastapi import HTTPException

        raise HTTPException(status_code=409, detail="Subscription belongs to another account")
    else:
        existing.subscription = dict(payload.subscription)
    await session.commit()


@router.post("/unsubscribe", status_code=204)
async def unsubscribe(
    payload: UnsubscribeRequest,
    user: CurrentActiveUser,
    session: DatabaseSession,
) -> None:
    await session.execute(
        delete(PushSubscription).where(
            PushSubscription.endpoint == payload.endpoint,
            PushSubscription.user_id == user.id,
        )
    )
    await session.commit()


async def send_push_to_all(title: str, body: str) -> None:
    """Send a push notification to every subscription; prune dead ones."""
    keys = _vapid_keys()
    if keys is None:
        return
    _, private_pem = keys

    from pywebpush import WebPushException, webpush

    from media_manager.database import SessionLocal

    if SessionLocal is None:
        return
    async with SessionLocal() as session:
        result = await session.execute(select(PushSubscription))
        subscriptions = list(result.scalars().all())
        dead_ids = []
        for sub in subscriptions:
            try:
                webpush(
                    subscription_info=sub.subscription,
                    data=json.dumps({"title": title, "body": body, "url": "/web/dashboard/notifications"}),
                    vapid_private_key=private_pem,
                    vapid_claims={"sub": "mailto:admin@media-manager.local"},
                    timeout=10,
                )
            except WebPushException as exc:
                status_code = getattr(exc.response, "status_code", None) if exc.response else None
                if status_code in (404, 410):
                    dead_ids.append(sub.id)
                else:
                    log.debug("Push to %s failed: %s", sub.endpoint[:60], exc)
            except Exception:
                log.exception("Push send failed")
        if dead_ids:
            await session.execute(
                delete(PushSubscription).where(PushSubscription.id.in_(dead_ids))
            )
            await session.commit()
