"""Reusable FastAPI dependencies: DB session, current user and RBAC checks."""
from typing import Annotated

import jwt
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.database import get_db
from app.core.exceptions import AuthenticationError, PermissionDeniedError
from app.core.security import decode_access_token
from app.models.role import Role
from app.models.user import User

bearer_scheme = HTTPBearer(auto_error=False)

DbSession = Annotated[Session, Depends(get_db)]


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    db: DbSession,
) -> User:
    if credentials is None:
        raise AuthenticationError("Not authenticated")
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
    except jwt.ExpiredSignatureError:
        raise AuthenticationError("Token has expired", code="token_expired")
    except (jwt.PyJWTError, ValueError, KeyError):
        raise AuthenticationError("Invalid token", code="invalid_token")

    user = db.scalar(
        select(User)
        .options(selectinload(User.roles).selectinload(Role.permissions))
        .where(User.id == user_id)
    )
    if user is None or not user.is_active or payload.get("tv") != user.token_version:
        raise AuthenticationError("Invalid token", code="invalid_token")
    return user


CurrentUserDep = Annotated[User, Depends(get_current_user)]


def require_permissions(*codes: str):
    """Dependency factory: the user must hold ALL listed permissions."""

    def checker(user: CurrentUserDep) -> User:
        missing = set(codes) - user.permission_codes
        if missing:
            raise PermissionDeniedError("You do not have permission to perform this action")
        return user

    return checker


def require_any_permission(*codes: str):
    """Dependency factory: the user must hold AT LEAST ONE of the listed permissions."""

    def checker(user: CurrentUserDep) -> User:
        if not set(codes) & user.permission_codes:
            raise PermissionDeniedError("You do not have permission to perform this action")
        return user

    return checker
