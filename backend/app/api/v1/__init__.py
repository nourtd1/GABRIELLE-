from fastapi import APIRouter

from . import auth, farms, crops, livestock, sales, expenses, sync

router = APIRouter()
router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(farms.router, prefix="/farms", tags=["farms"])
router.include_router(crops.router, prefix="/crops", tags=["crops"])
router.include_router(livestock.router, prefix="/livestock", tags=["livestock"])
router.include_router(sales.router, prefix="/sales", tags=["sales"])
router.include_router(expenses.router, prefix="/expenses", tags=["expenses"])
router.include_router(sync.router, prefix="/sync", tags=["sync"])
