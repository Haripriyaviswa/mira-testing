from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.core.security import password_policy_errors
from app.schemas.role import RoleSummary


def validate_password(value: str) -> str:
    problems = password_policy_errors(value)
    if problems:
        raise ValueError("Password needs " + ", ".join(problems))
    return value


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: EmailStr
    full_name: str
    is_active: bool
    roles: list[RoleSummary]
    last_login_at: datetime | None = None
    created_at: datetime


class CurrentUser(UserRead):
    permissions: list[str]


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=150)
    password: str
    role_ids: list[int] = Field(default_factory=list)
    is_active: bool = True

    _check_password = field_validator("password")(validate_password)

    @field_validator("email")
    @classmethod
    def _lower(cls, v: str) -> str:
        return v.lower()

    @field_validator("full_name")
    @classmethod
    def _strip(cls, v: str) -> str:
        return v.strip()


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    full_name: str | None = Field(default=None, min_length=2, max_length=150)
    role_ids: list[int] | None = None

    @field_validator("email")
    @classmethod
    def _lower(cls, v: str | None) -> str | None:
        return v.lower() if v else v


class UserStatusUpdate(BaseModel):
    is_active: bool
