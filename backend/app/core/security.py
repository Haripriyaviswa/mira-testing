"""Password hashing and JWT helpers."""
import re
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.core.config import settings

password_hasher = PasswordHash.recommended()  # Argon2id
# Used to burn comparable CPU time when the email is unknown (timing-attack defence).
DUMMY_HASH = password_hasher.hash("not-a-real-password-for-timing-only")

MIN_PASSWORD_LENGTH = 10


def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, hashed: str) -> tuple[bool, str | None]:
    """Return (is_valid, upgraded_hash_or_None)."""
    return password_hasher.verify_and_update(password, hashed)


def password_policy_errors(password: str) -> list[str]:
    errors = []
    if len(password) < MIN_PASSWORD_LENGTH:
        errors.append(f"at least {MIN_PASSWORD_LENGTH} characters")
    if not re.search(r"[A-Za-z]", password):
        errors.append("at least one letter")
    if not re.search(r"\d", password):
        errors.append("at least one number")
    if len(password) > 128:
        errors.append("at most 128 characters")
    return errors


def create_access_token(user_id: int, token_version: int, expires_delta: timedelta | None = None) -> str:
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    payload = {"sub": str(user_id), "tv": token_version, "iat": now, "exp": expire}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Decode and validate a token. Raises jwt.PyJWTError subclasses on failure."""
    return jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
        options={"require": ["exp", "sub", "iat"]},
    )
