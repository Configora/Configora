from aiogram import Router
from .user import start, shop, services, support, referral, test_account
from .payment import card
from .admin import payments as admin_payments
from .admin import panel as admin_panel


def setup_routers() -> Router:
    router = Router()

    # User
    router.include_router(start.router)
    router.include_router(shop.router)
    router.include_router(services.router)
    router.include_router(support.router)
    router.include_router(referral.router)
    router.include_router(test_account.router)

    # Payment
    router.include_router(card.router)

    # Admin
    router.include_router(admin_payments.router)
    router.include_router(admin_panel.router)

    return router
