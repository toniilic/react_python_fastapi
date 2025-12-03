from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.v1.auth import CurrentUser
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserRead


router = APIRouter()


DbSessionDep = Annotated[AsyncSession, Depends(get_db)]


@router.get("/me", response_model=UserRead)
async def read_current_user(current_user: CurrentUser, db: DbSessionDep) -> UserRead:  # noqa: ARG001
    """Return the currently authenticated user's profile.

    The current user is resolved via JWT in the Authorization header.
    """

    return UserRead.model_validate(current_user)
