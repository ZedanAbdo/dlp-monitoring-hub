from fastapi import APIRouter, Depends

from app.auth import CurrentUser, get_current_user
from app.schemas import CurrentUserResponse

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.get(
    "/me",
    response_model=CurrentUserResponse,
    summary="Get current user",
    description="Return the current user context. In MVP local mode this is backed by mock configuration.",
)
def get_me(current_user: CurrentUser = Depends(get_current_user)) -> CurrentUserResponse:
    return CurrentUserResponse(
        email=current_user.email,
        name=current_user.name,
        role=current_user.role,
        permissions={
            "can_write": current_user.can_write,
            "can_access_sensitive_settings": current_user.can_access_sensitive_settings,
        },
    )
