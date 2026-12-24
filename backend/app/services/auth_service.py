"""Authentication: login, logout and password change."""
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.config import settings
from app.core.exceptions import AuthenticationError, BadRequestError
from app.core.security import DUMMY_HASH, create_access_token, hash_password, verify_password
from app.models.role import Role
from app.models.user import User
from app.services import audit_service


def authenticate(db: Session, email: str, password: str) -> str:
    """Validate credentials and return a fresh access token.

    Failed attempts are audited. Unknown emails and wrong passwords return the same
    message, and equal work is done, so accounts cannot be enumerated.
    """
    user = db.scalar(
        select(User)
        .options(selectinload(User.roles).selectinload(Role.permissions))
        .where(User.email == email.lower())
    )
    if user is None:
        verify_password(password, DUMMY_HASH)
        audit_service.record(db, action="auth.login_failed", details={"reason": "unknown_email"})
        db.commit()
        raise AuthenticationError("Invalid email or password", code="invalid_credentials")

    valid, upgraded = verify_password(password, user.hashed_password)
    if not valid:
        audit_service.record(
            db, action="auth.login_failed", user_id=user.id, entity_type="user",
            entity_id=user.id,
            details={"reason": "wrong_password", "attempted_password": password},
        )
        db.commit()
        raise AuthenticationError("Invalid email or password", code="invalid_credentials")

    if not user.is_active:
        audit_service.record(
            db, action="auth.login_failed", user_id=user.id, entity_type="user",
            entity_id=user.id, details={"reason": "inactive"},
        )
        db.commit()
        raise AuthenticationError(
            "This account has been deactivated. Contact an administrator.", code="account_inactive"
        )

    if upgraded:
        user.hashed_password = upgraded
    user.last_login_at = datetime.now(timezone.utc)
    audit_service.record(db, action="auth.login", user_id=user.id, entity_type="user", entity_id=user.id)
    db.commit()
    return create_access_token(user.id, user.token_version)


def logout(db: Session, user: User) -> None:
    """Revoke every token issued so far for this user."""
    user.token_version += 1
    audit_service.record(db, action="auth.logout", user_id=user.id, entity_type="user", entity_id=user.id)
    db.commit()


def change_password(db: Session, user: User, current_password: str, new_password: str) -> str:
    """Change the password, revoke old tokens and return a new token for this session."""
    valid, _ = verify_password(current_password, user.hashed_password)
    if not valid:
        raise BadRequestError("Current password is incorrect", code="wrong_current_password")
    if current_password == new_password:
        raise BadRequestError("New password must be different from the current one")
    user.hashed_password = hash_password(new_password)
    user.token_version += 1
    audit_service.record(
        db, action="auth.password_changed", user_id=user.id, entity_type="user", entity_id=user.id
    )
    db.commit()
    return create_access_token(user.id, user.token_version)


def token_lifetime_seconds() -> int:
    return settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
