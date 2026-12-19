from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy import select

from core.database.models import User, Service
from core.database.database import async_session
from bot.locales import get_text

router = Router()


@router.message(F.text.in_(["🎁 اکانت تست", "🎁 Trial Account"]))
async def trial_account(message: Message):
    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        user = result.scalar_one_or_none()
        lang = user.language if user else "fa"

        if not user:
            return

        if user.is_banned:
            await message.answer(get_text(lang, "banned"))
            return

        # Simple check: if user already has any service, consider trial used
        services_result = await session.execute(
            select(Service).where(Service.user_id == user.id).limit(1)
        )
        existing = services_result.scalar_one_or_none()

        if existing:
            await message.answer(get_text(lang, "test_already_used"))
            return

        # TODO: Create real trial user on panel
        # For now just a placeholder message
        await message.answer(
            get_text(lang, "test_created", config="vless://trial-placeholder")
        )
