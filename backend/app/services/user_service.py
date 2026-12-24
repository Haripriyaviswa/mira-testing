"""User account management with privilege-escalation guards."""
import math

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import BadRequestError, ConflictError, NotFoundError, PermissionDeniedError
from app.core.permissions import SUPER_ADMIN
from app.core.security import hash_password
from app.models.role import Role
from app.models.user import User, user_roles
from app.schemas.user import UserCreate, UserUpdate
from app.services import audit_service

_USER_LOAD = selectinload(User.roles).selectinload(Role.permissions)

def _escape_like(term: str) -> str:
    """Escape SQL LIKE wildcards so a search for "a_b" does not match "axb"."""
    return term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")

def get_user(db: Session, user_id: int) -> User:
    user = db.scalar(select(User).options(_USER_LOAD).where(User.id == user_id))
    if user is None:
        raise NotFoundError("User not found")
    return user


def list_users(
    db: Session, *, page: int, page_size: int, search: str | None = None,
    is_active: bool | None = None, role_id: int | None = None,
) -> tuple[list[User], int]:
    stmt = select(User)
    if search:
        like = f"%{_escape_like(search.strip().lower())}%"
        stmt = stmt.where(
            or_(
                func.lower(User.email).like(like, escape="\\"),
                func.lower(User.full_name).like(like, escape="\\"),
            )
        )
    if is_active is not None:
        stmt = stmt.where(User.is_active == is_active)
    if role_id is not None:
        stmt = stmt.where(User.id.in_(select(user_roles.c.user_id).where(user_roles.c.role_id == role_id)))
    total = db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
    rows = db.scalars(
        stmt.options(_USER_LOAD).order_by(User.created_at.desc(), User.id.desc()).offset((page - 1) * page_size).limit(page_size)
    ).all()
    return list(rows), total


def page_count(total: int, page_size: int) -> int:
    return max(1, math.ceil(total / page_size))


def _load_roles(db: Session, role_ids: list[int]) -> list[Role]:
    ids = set(role_ids)
    if not ids:
        return []
    roles = list(db.scalars(select(Role).options(selectinload(Role.permissions)).where(Role.id.in_(ids))).all())
    if len(roles) != len(ids):
        raise BadRequestError("One or more roles do not exist")
    return roles


def _assert_can_assign(actor: User, roles: list[Role]) -> None:
    """An actor may only assign roles whose permissions they fully hold themselves."""
    needed: set[str] = set()
    for role in roles:
        if role.name == SUPER_ADMIN and SUPER_ADMIN not in {r.name for r in actor.roles}:
            raise PermissionDeniedError("Only a Super Admin can assign the Super Admin role")
        needed |= role.permission_codes
    missing = needed - actor.permission_codes
    if missing:
        raise PermissionDeniedError("You cannot assign roles with permissions you do not hold")


def _assert_can_manage(actor: User, target: User) -> None:
    """An actor cannot modify accounts that are more privileged than their own."""
    if target.id == actor.id:
        return
    if not target.permission_codes <= actor.permission_codes:
        raise PermissionDeniedError("You cannot manage a user with more permissions than you have")


def _is_super_admin(user: User) -> bool:
    return any(r.name == SUPER_ADMIN for r in user.roles)


def _active_super_admin_count(db: Session) -> int:
    return db.scalar(
        select(func.count(func.distinct(User.id)))
        .select_from(User).join(user_roles, user_roles.c.user_id == User.id)
        .join(Role, Role.id == user_roles.c.role_id)
        .where(Role.name == SUPER_ADMIN, User.is_active.is_(True))
    ) or 0


def _email_taken(db: Session, email: str, exclude_id: int | None = None) -> bool:
    stmt = select(func.count()).select_from(User).where(User.email == email.lower())
    if exclude_id is not None:
        stmt = stmt.where(User.id != exclude_id)
    return bool(db.scalar(stmt))


def create_user(db: Session, actor: User, data: UserCreate) -> User:
    if _email_taken(db, data.email):
        raise ConflictError("A user with this email already exists", code="email_taken")
    roles = _load_roles(db, data.role_ids)
    _assert_can_assign(actor, roles)
    user = User(
        email=data.email, full_name=data.full_name,
        hashed_password=hash_password(data.password),
        is_active=data.is_active, roles=roles,
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        raise ConflictError("A user with this email already exists", code="email_taken")
    audit_service.record(
        db, action="user.created", user_id=actor.id, entity_type="user", entity_id=user.id,
        details={"email": user.email, "roles": sorted(r.name for r in roles)},
    )
    db.commit()
    return get_user(db, user.id)


def update_user(db: Session, actor: User, user_id: int, data: UserUpdate) -> User:
    user = get_user(db, user_id)
    _assert_can_manage(actor, user)
    changes: dict = {}

    if data.email is not None and data.email != user.email:
        if _email_taken(db, data.email, exclude_id=user.id):
            raise ConflictError("A user with this email already exists", code="email_taken")
        changes["email"] = [user.email, data.email]
        user.email = data.email
    if data.full_name is not None and data.full_name.strip() != user.full_name:
        user.full_name = data.full_name.strip()
        changes["full_name"] = True

    if data.role_ids is not None:
        if user.id == actor.id:
            raise PermissionDeniedError("You cannot change your own roles", code="self_role_change")
        roles = _load_roles(db, data.role_ids)
        _assert_can_assign(actor, roles)
        if _is_super_admin(user) and SUPER_ADMIN not in {r.name for r in roles} \
                and user.is_active and _active_super_admin_count(db) <= 1:
            raise BadRequestError("The last active Super Admin cannot lose that role")
        before = sorted(r.name for r in user.roles)
        user.roles = roles
        user.token_version += 1  # permissions changed: force a fresh login
        changes["roles"] = [before, sorted(r.name for r in roles)]

    if changes:
        audit_service.record(
            db, action="user.updated", user_id=actor.id, entity_type="user", entity_id=user.id,
            details={"changes": changes},
        )
    db.commit()
    return get_user(db, user.id)


def set_user_status(db: Session, actor: User, user_id: int, is_active: bool) -> User:
    user = get_user(db, user_id)
    if user.id == actor.id:
        raise PermissionDeniedError("You cannot change your own active status", code="self_status_change")
    _assert_can_manage(actor, user)
    if not is_active and user.is_active and _is_super_admin(user) and _active_super_admin_count(db) <= 1:
        raise BadRequestError("The last active Super Admin cannot be deactivated")
    if user.is_active != is_active:
        user.is_active = is_active
        if not is_active:
            user.token_version += 1  # revoke existing sessions immediately
        audit_service.record(
            db, action="user.activated" if is_active else "user.deactivated",
            user_id=actor.id, entity_type="user", entity_id=user.id,
        )
    db.commit()
    return get_user(db, user.id)
