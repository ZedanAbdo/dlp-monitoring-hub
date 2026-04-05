from fastapi import APIRouter, Depends

from app.auth import CurrentUser, require_manager_access
from app.schemas import SensitiveAreaPlaceholderResponse

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get(
    "/auth-placeholder",
    response_model=SensitiveAreaPlaceholderResponse,
    summary="Future auth integration placeholder",
    description="Reserved for future SSO, group mapping, and RBAC administration. MVP keeps this as a protected placeholder.",
)
def get_auth_integration_placeholder(
    current_user: CurrentUser = Depends(require_manager_access),
) -> SensitiveAreaPlaceholderResponse:
    return SensitiveAreaPlaceholderResponse(
        area="auth_integration",
        status="placeholder",
        message=(
            "Future SSO, group mapping, and sensitive identity configuration will plug in here. "
            "Manager access is required because this area will control org-wide permissions."
        ),
        visible_to_role=current_user.role,
    )
