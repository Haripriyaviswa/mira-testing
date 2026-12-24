from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.core.dependencies import CurrentUserDep, DbSession, require_permissions
from app.models.user import User
from app.schemas.common import Page
from app.schemas.user import UserCreate, UserRead, UserStatusUpdate, UserUpdate
from app.services import user_service

router = APIRouter(prefix="/users", tags=["Users"])

ViewUser = Annotated[User, Depends(require_permissions("users.view"))]
ManageUser = Annotated[User, Depends(require_permissions("users.manage"))]


@router.get("", response_model=Page[UserRead])
def list_users(
    _: ViewUser, db: DbSession,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: str | None = Query(None, max_length=100),
    is_active: bool | None = None,
    role_id: int | None = None,
) -> Page[UserRead]:
    users, total = user_service.list_users(
        db, page=page, page_size=page_size, search=search, is_active=is_active, role_id=role_id
    )
    return Page[UserRead](
        items=[UserRead.model_validate(u) for u in users], total=total, page=page,
        page_size=page_size, pages=user_service.page_count(total, page_size),
    )


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, actor: ManageUser, db: DbSession) -> User:
    return user_service.create_user(db, actor, payload)


@router.get("/{user_id}", response_model=UserRead)
def get_user(user_id: int, _: ViewUser, db: DbSession) -> User:
    return user_service.get_user(db, user_id)


@router.patch("/{user_id}", response_model=UserRead)
def update_user(user_id: int, payload: UserUpdate, actor: ManageUser, db: DbSession) -> User:
    return user_service.update_user(db, actor, user_id, payload)


@router.patch("/{user_id}/status", response_model=UserRead)
def update_user_status(user_id: int, payload: UserStatusUpdate, actor: CurrentUserDep, db: DbSession) -> User:
    return user_service.set_user_status(db, actor, user_id, payload.is_active)
