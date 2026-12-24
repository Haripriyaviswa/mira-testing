from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.core.dependencies import DbSession, require_any_permission, require_permissions
from app.models.user import User
from app.schemas.role import PermissionRead, RoleCreate, RolePermissionsUpdate, RoleRead
from app.services import role_service

router = APIRouter(tags=["Roles and permissions"])

# Staff who manage users need the role list to assign roles.
CanListRoles = Annotated[User, Depends(require_any_permission("roles.view", "roles.manage", "users.manage"))]
CanViewPermissions = Annotated[User, Depends(require_any_permission("roles.view", "roles.manage"))]
CanManageRoles = Annotated[User, Depends(require_permissions("roles.manage"))]


@router.get("/roles", response_model=list[RoleRead])
def list_roles(_: CanListRoles, db: DbSession):
    return role_service.list_roles(db)


@router.get("/permissions", response_model=list[PermissionRead])
def list_permissions(_: CanViewPermissions, db: DbSession):
    return role_service.list_permissions(db)


@router.post("/roles", response_model=RoleRead, status_code=status.HTTP_201_CREATED)
def create_role(payload: RoleCreate, actor: CanManageRoles, db: DbSession):
    return role_service.create_role(db, actor, payload)


@router.put("/roles/{role_id}/permissions", response_model=RoleRead)
def set_role_permissions(role_id: int, payload: RolePermissionsUpdate, actor: CanManageRoles, db: DbSession):
    return role_service.set_role_permissions(db, actor, role_id, payload.permission_ids)
