"""Role and permission management."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import BadRequestError, ConflictError, NotFoundError, PermissionDeniedError
from app.core.permissions import SUPER_ADMIN
from app.models.permission import Permission
from app.models.role import Role
from app.models.user import User
from app.schemas.role import RoleCreate
from app.services import audit_service


def list_roles(db: Session) -> list[Role]:
    return list(
        db.scalars(select(Role).options(selectinload(Role.permissions)).order_by(Role.id)).all()
    )


def list_permissions(db: Session) -> list[Permission]:
    return list(db.scalars(select(Permission).order_by(Permission.code)).all())


def get_role(db: Session, role_id: int) -> Role:
    role = db.scalar(select(Role).options(selectinload(Role.permissions)).where(Role.id == role_id))
    if role is None:
        raise NotFoundError("Role not found")
    return role


def _load_permissions(db: Session, permission_ids: list[int]) -> list[Permission]:
    ids = set(permission_ids)
    if not ids:
        return []
    permissions = list(db.scalars(select(Permission).where(Permission.id.in_(ids))).all())
    if len(permissions) != len(ids):
        raise BadRequestError("One or more permissions do not exist")
    return permissions


def _assert_actor_holds(actor: User, codes: set[str]) -> None:
    """Prevent privilege escalation: an actor can only hand out permissions they hold."""
    missing = codes - actor.permission_codes
    if missing:
        raise PermissionDeniedError(
            "You cannot grant permissions you do not hold: " + ", ".join(sorted(missing))
        )


def create_role(db: Session, actor: User, data: RoleCreate) -> Role:
    exists = db.scalar(select(func.count()).select_from(Role).where(func.lower(Role.name) == data.name.lower()))
    if exists:
        raise ConflictError("A role with this name already exists")
    permissions = _load_permissions(db, data.permission_ids)
    _assert_actor_holds(actor, {p.code for p in permissions})
    role = Role(name=data.name, description=data.description, is_system=False, permissions=permissions)
    db.add(role)
    db.flush()
    audit_service.record(
        db, action="role.created", user_id=actor.id, entity_type="role", entity_id=role.id,
        details={"name": role.name, "permissions": sorted(p.code for p in permissions)},
    )
    db.commit()
    return get_role(db, role.id)


def set_role_permissions(db: Session, actor: User, role_id: int, permission_ids: list[int]) -> Role:
    role = get_role(db, role_id)
    if role.name == SUPER_ADMIN:
        raise PermissionDeniedError("The Super Admin role cannot be modified")
    new_permissions = _load_permissions(db, permission_ids)
    # Both what the role has now and what it will have must be within the actor's own reach.
    _assert_actor_holds(actor, role.permission_codes)
    _assert_actor_holds(actor, {p.code for p in new_permissions})
    before = sorted(role.permission_codes)
    role.permissions = new_permissions
    audit_service.record(
        db, action="role.permissions_changed", user_id=actor.id, entity_type="role", entity_id=role.id,
        details={"role": role.name, "before": before, "after": sorted(p.code for p in new_permissions)},
    )
    db.commit()
    return get_role(db, role.id)
