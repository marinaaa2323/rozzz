from pydantic import EmailStr, Field

from app.schemas.common import ORMModel


class LoginRequest(ORMModel):
    email: EmailStr
    password: str = Field(min_length=1)


class RefreshRequest(ORMModel):
    refresh_token: str = Field(min_length=1)


class TokenPair(ORMModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
