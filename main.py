import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from core.config import settings
from core.database import init_db
from core.panels import PasargadPanel, panel_manager
from bot.handlers import setup_routers

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("Configora")


def register_panels():
    """Register available panels."""
    if settings.PASARGUARD_BASE_URL and settings.PASARGUARD_USERNAME and settings.PASARGUARD_PASSWORD:
        pasargad = PasargadPanel(
            base_url=settings.PASARGUARD_BASE_URL,
            username=settings.PASARGUARD_USERNAME,
            password=settings.PASARGUARD_PASSWORD,
            verify_ssl=settings.PASARGUARD_VERIFY_SSL,
        )
        panel_manager.register(pasargad)
        logger.info("PasarGuard panel registered.")
    else:
        logger.warning("PasarGuard panel credentials not set. Panel features disabled.")


async def main():
    logger.info("Starting Configora...")

    # Initialize database
    await init_db()
    logger.info("Database initialized.")

    # Register panels
    register_panels()

    # Bot & Dispatcher
    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher()
    dp.include_router(setup_routers())

    logger.info("Bot is starting...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
