"""Idempotent seeding of permissions and the initial roles."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.permissions import (
    ALL_PERMISSION_CODES, DEFAULT_ROLE_PERMISSIONS, PERMISSIONS, ROLE_DESCRIPTIONS, SUPER_ADMIN,
)
from app.core.security import hash_password
from app.models.permission import Permission
from app.models.role import Role
from app.models.user import User
from app.services import audit_service


def seed_roles_and_permissions(db: Session) -> dict[str, int]:
    """Create any missing permissions and roles. Safe to run repeatedly.

    Existing roles keep whatever permissions an administrator gave them. The exception
    is Super Admin, which is always re-synced to hold every permission (so permissions
    added in later phases reach it automatically).
    """
    created = {"permissions": 0, "roles": 0}

    existing_perms = {p.code: p for p in db.scalars(select(Permission)).all()}
    for code, description in PERMISSIONS:
        if code not in existing_perms:
            perm = Permission(code=code, description=description)
            db.add(perm)
            existing_perms[code] = perm
            created["permissions"] += 1
    db.flush()

    existing_roles = {r.name: r for r in db.scalars(select(Role)).all()}
    for name, codes in DEFAULT_ROLE_PERMISSIONS.items():
        role = existing_roles.get(name)
        if role is None:
            role = Role(name=name, description=ROLE_DESCRIPTIONS[name], is_system=True)
            role.permissions = [existing_perms[c] for c in codes]
            db.add(role)
            created["roles"] += 1
        elif name == SUPER_ADMIN:
            role.permissions = [existing_perms[c] for c in ALL_PERMISSION_CODES]
    db.commit()
    return created


def create_super_admin(db: Session, email: str, full_name: str, password: str) -> User:
    """Create the first (or an additional) Super Admin account. Used by the CLI only."""
    role = db.scalar(select(Role).where(Role.name == SUPER_ADMIN))
    if role is None:
        raise RuntimeError("Roles are not seeded yet. Run: python -m app.cli init-db")
    if db.scalar(select(User).where(User.email == email.lower())):
        raise ValueError(f"A user with email {email} already exists")
    user = User(
        email=email.lower(), full_name=full_name.strip(),
        hashed_password=hash_password(password), is_active=True, roles=[role],
    )
    db.add(user)
    db.flush()
    audit_service.record(
        db, action="user.super_admin_created", entity_type="user", entity_id=user.id,
        details={"email": user.email, "via": "cli"},
    )
    db.commit()
    return user
