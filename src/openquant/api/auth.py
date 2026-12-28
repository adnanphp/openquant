"""JWT auth: password hashing, token creation, current-user dependency."""
from __future__ import annotations

from datetime import datetime, timedelta, UTC

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel
from sqlalchemy import BigInteger, Boolean, Column, DateTime, MetaData, String, Table, select
from sqlalchemy.dialects.postgresql import insert

from openquant.api.config import get_api_settings
from openquant.storage.postgres import get_engine

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

metadata = MetaData()

users = Table(
    "api_users",
    metadata,
    Column("id", BigInteger, primary_key=True, autoincrement=True),
    Column("username", String(64), nullable=False, unique=True),
    Column("email", String(255), nullable=False, unique=True),
    Column("hashed_password", String(255), nullable=False),
    Column("role", String(32), nullable=False, server_default="user"),
    Column("is_active", Boolean, nullable=False, server_default="true"),
    Column("created_at", DateTime(timezone=True), nullable=False),
)


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str
    role: str
    exp: int
    type: str


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(subject: str, role: str) -> str:
    s = get_api_settings()
    expire = datetime.now(UTC) + timedelta(minutes=s.access_token_expire_minutes)
    payload = {"sub": subject, "role": role, "exp": expire, "type": "access"}
    return jwt.encode(payload, s.jwt_secret, algorithm=s.jwt_algorithm)


def create_refresh_token(subject: str, role: str) -> str:
    s = get_api_settings()
    expire = datetime.now(UTC) + timedelta(days=s.refresh_token_expire_days)
    payload = {"sub": subject, "role": role, "exp": expire, "type": "refresh"}
    return jwt.encode(payload, s.jwt_secret, algorithm=s.jwt_algorithm)


def decode_token(token: str) -> TokenPayload:
    s = get_api_settings()
    try:
        payload = jwt.decode(token, s.jwt_secret, algorithms=[s.jwt_algorithm])
        return TokenPayload(**payload)
    except JWTError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        ) from exc


async def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    payload = decode_token(token)
    if payload.type != "access":
        raise HTTPException(status_code=401, detail="Not an access token")
    engine = get_engine()
    with engine.connect() as conn:
        row = conn.execute(
            select(users).where(users.c.username == payload.sub)
        ).first()
    if row is None:
        raise HTTPException(status_code=401, detail="User not found")
    user = dict(row._mapping)
    if not user["is_active"]:
        raise HTTPException(status_code=403, detail="Inactive user")
    return user


def require_role(role: str):
    async def _checker(user: dict = Depends(get_current_user)) -> dict:
        if user["role"] != role and user["role"] != "admin":
            raise HTTPException(status_code=403, detail=f"Role {role} required")
        return user
    return _checker
