"""WebAuthn passkey registration and passwordless login.

Passkeys are stored per user in the ``passkey`` table. Registration
requires an authenticated session; login issues the normal auth cookie
after a successful assertion, so passkeys act as a phishing-resistant
first factor (and work with discoverable credentials on iOS/macOS).
Challenges are kept in memory for a few minutes (single-process app).
"""

import json
import logging
import os
import time
import uuid
from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from webauthn import (
    generate_authentication_options,
    generate_registration_options,
    options_to_json,
    verify_authentication_response,
    verify_registration_response,
)
from webauthn.helpers.structs import (
    AuthenticatorSelectionCriteria,
    PublicKeyCredentialDescriptor,
    ResidentKeyRequirement,
    UserVerificationRequirement,
)

from media_manager.auth.db import Passkey, User
from media_manager.auth.users import cookie_auth_backend, current_active_user
from media_manager.database import get_async_session

log = logging.getLogger(__name__)

router = APIRouter()

_CHALLENGE_TTL_SECONDS = 300
_reg_challenges: dict[str, tuple[bytes, float]] = {}
_auth_challenges: dict[str, tuple[bytes, float]] = {}


def _rp_id(request: Request) -> str:
    return os.getenv("MEDIAMANAGER_PASSKEY_RP_ID") or (request.url.hostname or "localhost")


def _rp_name() -> str:
    return os.getenv("MEDIAMANAGER_PASSKEY_RP_NAME", "MediaManager")


def _origin(request: Request) -> str:
    return request.headers.get("origin") or str(request.base_url).rstrip("/")


def _prune(store: dict[str, tuple[bytes, float]]) -> None:
    now = time.time()
    for key in [k for k, (_, exp) in store.items() if exp < now]:
        del store[key]


def _put_challenge(store: dict[str, tuple[bytes, float]], key: str, challenge: bytes) -> None:
    _prune(store)
    store[key] = (challenge, time.time() + _CHALLENGE_TTL_SECONDS)


def _pop_challenge(store: dict[str, tuple[bytes, float]], key: str) -> bytes:
    _prune(store)
    entry = store.pop(key, None)
    if entry is None:
        msg = "Passkey challenge expired or not found — please try again."
        raise HTTPException(status_code=400, detail=msg)
    return entry[0]


class PasskeyPublic(BaseModel):
    id: uuid.UUID
    name: str
    transports: list[str] | None = None
    created_at: datetime | None = None
    last_used_at: datetime | None = None


class RegisterVerifyRequest(BaseModel):
    credential: dict[str, Any]
    name: str = Field(default="", max_length=128)


class LoginOptionsResponse(BaseModel):
    state: str
    options: dict[str, Any]


class LoginVerifyRequest(BaseModel):
    state: str
    credential: dict[str, Any]


async def _user_passkeys(session: AsyncSession, user_id: uuid.UUID) -> list[Passkey]:
    result = await session.execute(
        select(Passkey).where(Passkey.user_id == user_id).order_by(Passkey.created_at)
    )
    return list(result.scalars().all())


def _to_public(pk: Passkey) -> PasskeyPublic:
    return PasskeyPublic(
        id=pk.id,
        name=pk.name or "",
        transports=list(pk.transports) if pk.transports else None,
        created_at=pk.created_at,
        last_used_at=pk.last_used_at,
    )


@router.get("", response_model=list[PasskeyPublic])
async def list_passkeys(
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session),
) -> list[PasskeyPublic]:
    return [_to_public(pk) for pk in await _user_passkeys(session, user.id)]


@router.post("/register/options")
async def register_options(
    request: Request,
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session),
) -> dict[str, Any]:
    existing = await _user_passkeys(session, user.id)
    options = generate_registration_options(
        rp_id=_rp_id(request),
        rp_name=_rp_name(),
        user_id=str(user.id).encode(),
        user_name=user.email,
        user_display_name=user.email,
        authenticator_selection=AuthenticatorSelectionCriteria(
            resident_key=ResidentKeyRequirement.PREFERRED,
            user_verification=UserVerificationRequirement.PREFERRED,
        ),
        exclude_credentials=[
            PublicKeyCredentialDescriptor(
                id=pk.credential_id,
                transports=pk.transports or [],
            )
            for pk in existing
        ],
    )
    _put_challenge(_reg_challenges, str(user.id), options.challenge)
    return json.loads(options_to_json(options))


@router.post("/register/verify", response_model=PasskeyPublic)
async def register_verify(
    payload: RegisterVerifyRequest,
    request: Request,
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session),
) -> PasskeyPublic:
    challenge = _pop_challenge(_reg_challenges, str(user.id))
    try:
        verification = verify_registration_response(
            credential=payload.credential,
            expected_challenge=challenge,
            expected_rp_id=_rp_id(request),
            expected_origin=_origin(request),
            require_user_verification=False,
        )
    except Exception as exc:
        log.warning("Passkey registration verification failed for %s: %s", user.email, exc)
        raise HTTPException(
            status_code=400, detail="Passkey registration failed — please try again."
        ) from exc

    transports = payload.credential.get("response", {}).get("transports") or (
        list(verification.transports) if getattr(verification, "transports", None) else None
    )
    passkey = Passkey(
        user_id=user.id,
        credential_id=verification.credential_id,
        public_key=verification.public_key,
        sign_count=getattr(verification, "sign_count", 0) or 0,
        transports=transports,
        name=payload.name.strip()[:128],
    )
    session.add(passkey)
    await session.commit()
    await session.refresh(passkey)
    log.info("Passkey registered for %s", user.email)
    return _to_public(passkey)


@router.delete("/{passkey_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_passkey(
    passkey_id: uuid.UUID,
    user: User = Depends(current_active_user),
    session: AsyncSession = Depends(get_async_session),
) -> None:
    passkey = await session.get(Passkey, passkey_id)
    if passkey is None or passkey.user_id != user.id:
        raise HTTPException(status_code=404, detail="Passkey not found")
    await session.delete(passkey)
    await session.commit()


@router.post("/login/options", response_model=LoginOptionsResponse)
async def login_options(request: Request) -> LoginOptionsResponse:
    options = generate_authentication_options(
        rp_id=_rp_id(request),
        user_verification=UserVerificationRequirement.PREFERRED,
    )
    state = uuid.uuid4().hex
    _put_challenge(_auth_challenges, state, options.challenge)
    return LoginOptionsResponse(state=state, options=json.loads(options_to_json(options)))


@router.post("/login/verify")
async def login_verify(
    payload: LoginVerifyRequest,
    request: Request,
    session: AsyncSession = Depends(get_async_session),
) -> Response:
    challenge = _pop_challenge(_auth_challenges, payload.state)
    credential_id_b64 = payload.credential.get("id", "")
    from webauthn import base64url_to_bytes

    try:
        credential_id = base64url_to_bytes(credential_id_b64)
    except Exception:
        try:
            credential_id = base64url_to_bytes(credential_id_b64.rstrip("="))
        except Exception as exc:
            raise HTTPException(status_code=400, detail="Invalid credential id") from exc

    result = await session.execute(
        select(Passkey).where(Passkey.credential_id == credential_id)
    )
    passkey = result.scalar_one_or_none()
    if passkey is None:
        raise HTTPException(status_code=401, detail="Unknown passkey")

    try:
        verification = verify_authentication_response(
            credential=payload.credential,
            expected_challenge=challenge,
            expected_rp_id=_rp_id(request),
            expected_origin=_origin(request),
            credential_public_key=passkey.public_key,
            credential_current_sign_count=passkey.sign_count or 0,
            require_user_verification=False,
        )
    except Exception as exc:
        log.warning("Passkey login verification failed: %s", exc)
        raise HTTPException(
            status_code=401, detail="Passkey login failed — please try again."
        ) from exc

    passkey.sign_count = getattr(verification, "new_sign_count", passkey.sign_count) or 0
    passkey.last_used_at = datetime.now(UTC).replace(tzinfo=None)
    user = await session.get(User, passkey.user_id)
    await session.commit()
    if user is None or not user.is_active or not user.is_verified:
        raise HTTPException(status_code=401, detail="User account is not active")

    strategy = cookie_auth_backend.get_strategy()
    return await cookie_auth_backend.login(strategy, user)
