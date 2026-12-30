"""Auth endpoints: register, login, refresh."""

from __future__ import annotations

from collections import defaultdict
from datetime import UTC, datetime
from time import time as _now

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

from openquant.api.auth import (
    Token,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    users,
    verify_password,
)
from openquant.storage.postgres import get_engine

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


@router.post("/register", status_code=201)
async def register(body: RegisterRequest) -> dict:
    engine = get_engine()
    with engine.begin() as conn:
        exists = conn.execute(
            select(users).where((users.c.username == body.username) | (users.c.email == body.email))
        ).first()
        if exists:
            raise HTTPException(status_code=409, detail="Username or email taken")
        conn.execute(
            insert(users).values(
                username=body.username,
                email=body.email,
                hashed_password=hash_password(body.password),
                role="user",
                is_active=True,
                created_at=datetime.now(UTC),
            )
        )
    return {"detail": "registered", "username": body.username}


# --- Simple in-memory login rate limiter (A07: auth failures) ---

_LOGIN_ATTEMPTS: dict[str, list[float]] = defaultdict(list)
_LOGIN_WINDOW = 60.0
_LOGIN_MAX = 5


def _check_login_rate(request) -> None:
    if request is None:
        return
    ip = request.client.host if request.client else "unknown"
    now = _now()
    attempts = [t for t in _LOGIN_ATTEMPTS[ip] if now - t < _LOGIN_WINDOW]
    if len(attempts) >= _LOGIN_MAX:
        raise HTTPException(status_code=429, detail="Too many login attempts")
    attempts.append(now)
    _LOGIN_ATTEMPTS[ip] = attempts


@router.post("/login", response_model=Token)
async def login(form: OAuth2PasswordRequestForm = Depends(), request: Request | None = None) -> Token:
    """Login with a simple in-memory rate limit (5 attempts / minute / IP)."""
    _check_login_rate(request)
    engine = get_engine()
    with engine.connect() as conn:
        row = conn.execute(select(users).where(users.c.username == form.username)).first()
    if row is None or not verify_password(form.password, row.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not row.is_active:
        raise HTTPException(status_code=403, detail="Inactive user")
    return Token(
        access_token=create_access_token(row.username, row.role),
        refresh_token=create_refresh_token(row.username, row.role),
    )


@router.post("/refresh", response_model=Token)
async def refresh(body: RefreshRequest) -> Token:
    payload = decode_token(body.refresh_token)
    if payload.type != "refresh":
        raise HTTPException(status_code=401, detail="Not a refresh token")
    return Token(
        access_token=create_access_token(payload.sub, payload.role),
        refresh_token=create_refresh_token(payload.sub, payload.role),
    )
