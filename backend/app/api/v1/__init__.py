from fastapi import APIRouter

from . import auth, billing, users


router = APIRouter()

router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(users.router, prefix="/users", tags=["users"])
router.include_router(billing.router, prefix="/billing", tags=["billing"])
