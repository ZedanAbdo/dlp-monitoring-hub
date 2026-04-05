from enum import Enum

from fastapi import Depends, Header, HTTPException, status
from pydantic import BaseModel

from app.config import settings


class UserRole(str, Enum):
    analyst = "analyst"
    manager = "manager"
    readonly_audit = "readonly_audit"


class CurrentUser(BaseModel):
    email: str
    name: str
    role: UserRole

    @property
    def can_write(self) -> bool:
        return self.role in {UserRole.analyst, UserRole.manager}

    @property
    def can_access_sensitive_settings(self) -> bool:
        return self.role == UserRole.manager


def get_current_user(
    x_mock_user_email: str | None = Header(default=None),
    x_mock_user_name: str | None = Header(default=None),
    x_mock_user_role: str | None = Header(default=None),
) -> CurrentUser:
    # Future SSO integration plugs in here. A real implementation can inspect
    # bearer tokens, session cookies, or an upstream identity header and then
    # map identity provider groups to the internal UserRole values below.
    role_value = x_mock_user_role or settings.mock_user_role
    try:
        role = UserRole(role_value)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported user role: {role_value}",
        ) from exc

    return CurrentUser(
        email=x_mock_user_email or settings.mock_user_email,
        name=x_mock_user_name or settings.mock_user_name,
        role=role,
    )


def require_write_access(current_user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    if current_user.can_write:
        return current_user
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="This action requires analyst or manager access",
    )


def require_manager_access(current_user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    if current_user.can_access_sensitive_settings:
        return current_user
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="This area is reserved for manager access",
    )
