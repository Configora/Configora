from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy import select

from core.database.models import User
from core.database.database import async_session
from bot.locales import get_text

router = Router()


@router.message(F.text.in_(["👥 معرفی دوستان", "👥 Referral"]))
async def referral_info(message: Message):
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

        bot_info = await message.bot.get_me()
        link = f"https://t.me/{bot_info.username}?start=ref_{user.telegram_id}"

        text = get_text(lang, "referral_info", link=link)
        await message.answer(text)
