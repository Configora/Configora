from aiogram import Router
from .user import start, shop, services, support, referral, test_account


def setup_routers() -> Router:
    router = Router()
    router.include_router(start.router)
    router.include_router(shop.router)
    router.include_router(services.router)
    router.include_router(support.router)
    router.include_router(referral.router)
    router.include_router(test_account.router)
    return router
