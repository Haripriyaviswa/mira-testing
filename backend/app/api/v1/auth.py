from fastapi import APIRouter, status

from app.core.dependencies import CurrentUserDep, DbSession
from app.schemas.auth import ChangePasswordRequest, LoginRequest, TokenResponse
from app.schemas.common import Message
from app.schemas.user import CurrentUser, UserRead
from app.services import auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: DbSession) -> TokenResponse:
    token = auth_service.authenticate(db, payload.email, payload.password)
    return TokenResponse(access_token=token, expires_in=auth_service.token_lifetime_seconds())


@router.get("/me", response_model=CurrentUser)
def me(user: CurrentUserDep) -> CurrentUser:
    data = UserRead.model_validate(user).model_dump()
    return CurrentUser(**data, permissions=sorted(user.permission_codes))


@router.post("/logout", response_model=Message)
def logout(user: CurrentUserDep, db: DbSession) -> Message:
    auth_service.logout(db, user)
    return Message(message="Logged out")


@router.post("/change-password", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def change_password(payload: ChangePasswordRequest, user: CurrentUserDep, db: DbSession) -> TokenResponse:
    token = auth_service.change_password(db, user, payload.current_password, payload.new_password)
    return TokenResponse(access_token=token, expires_in=auth_service.token_lifetime_seconds())
