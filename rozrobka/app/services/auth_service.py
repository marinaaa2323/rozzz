from __future__ import annotations

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.revoked_refresh_token import RevokedRefreshToken
from app.models.user import User
from app.repositories.user_repository import UserRepository

password_hasher = PasswordHasher()


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return password_hasher.verify(password_hash, password)
    except VerifyMismatchError:
        return False


class AuthService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.users = UserRepository(session)

    def authenticate(self, email: str, password: str) -> User:
        user = self.users.get_by_email(email)
        if not user or not verify_password(password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Неправильний email або пароль",
            )
        return user

    def create_access_token(self, user: User) -> str:
        now = datetime.now(UTC)
        payload = {
            "sub": str(user.id),
            "email": user.email,
            "role": user.role.value,
            "type": "access",
            "iat": now,
            "exp": now + timedelta(minutes=settings.access_token_minutes),
            "jti": str(uuid4()),
        }
        return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)

    def create_refresh_token(self, user: User) -> str:
        now = datetime.now(UTC)
        payload = {
            "sub": str(user.id),
            "type": "refresh",
            "iat": now,
            "exp": now + timedelta(days=settings.refresh_token_days),
            "jti": str(uuid4()),
        }
        return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)

    def decode_token(self, token: str, token_type: str) -> dict:
        try:
            payload = jwt.decode(
                token,
                settings.jwt_secret_key,
                algorithms=[settings.jwt_algorithm],
            )
        except jwt.ExpiredSignatureError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Токен прострочено"
            ) from exc
        except jwt.InvalidTokenError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Недійсний токен"
            ) from exc

        if payload.get("type") != token_type:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Недійсний тип токена"
            )
        return payload

    def get_user_from_access_token(self, token: str) -> User:
        payload = self.decode_token(token, "access")
        user = self.users.get_by_id(int(payload["sub"]))
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Користувача не знайдено"
            )
        return user

    def refresh_access_token(self, refresh_token: str) -> tuple[str, str]:
        payload = self.decode_token(refresh_token, "refresh")
        jti = payload["jti"]
        revoked = self.session.scalar(
            select(RevokedRefreshToken).where(RevokedRefreshToken.jti == jti)
        )
        if revoked:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh-токен відкликано",
            )

        self.session.add(RevokedRefreshToken(jti=jti))
        self.session.commit()

        user = self.users.get_by_id(int(payload["sub"]))
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Користувача не знайдено"
            )
        return self.create_access_token(user), self.create_refresh_token(user)

    def revoke_refresh_token(self, refresh_token: str) -> None:
        payload = self.decode_token(refresh_token, "refresh")
        jti = payload["jti"]
        existing = self.session.scalar(
            select(RevokedRefreshToken).where(RevokedRefreshToken.jti == jti)
        )
        if not existing:
            self.session.add(RevokedRefreshToken(jti=jti))
            self.session.commit()
