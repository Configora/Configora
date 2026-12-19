import asyncio
import logging
from core.database import init_db
from core.config import settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("Configora")


async def main():
    logger.info("Starting Configora...")
    logger.info(f"Default language: {settings.DEFAULT_LANGUAGE}")
    
    # Initialize database
    await init_db()
    logger.info("Database initialized.")

    # TODO: Start Telegram bot
    # TODO: Start Web admin panel

    logger.info("Configora is ready (core only).")


if __name__ == "__main__":
    asyncio.run(main())
