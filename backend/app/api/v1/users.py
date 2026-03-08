"""User routes: GET /users/me (current user profile and permissions)."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import CurrentUser, get_current_user
from app.db.repositories.user import UserRepository
from app.db.session import get_session
from app.schemas.auth import CurrentUserResponse

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=CurrentUserResponse)
async def get_me(
    current_user: CurrentUser = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> CurrentUserResponse:
    """Return current authenticated user profile and permission keys."""
    user_repo = UserRepository(session)
    user = await user_repo.get_by_id(current_user.user_id)
    if user is None:
        # Token valid but user deleted - still return from claims for consistency
        return CurrentUserResponse(
            user_id=current_user.user_id,
            email=current_user.email,
            first_name="",
            last_name=None,
            tenant_id=current_user.tenant_id,
            is_system_user=current_user.is_system_user,
            permissions=current_user.permissions,
        )
    return CurrentUserResponse(
        user_id=user.user_id,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
        tenant_id=current_user.tenant_id,
        is_system_user=user.is_system_user,
        permissions=current_user.permissions,
    )
