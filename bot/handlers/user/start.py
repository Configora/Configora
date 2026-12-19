from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.models import User
from core.database.database import async_session
from bot.locales import get_text
from bot.keyboards.user import main_menu_keyboard, language_keyboard

router = Router()


async def get_or_create_user(
    session: AsyncSession,
    telegram_id: int,
    username: str | None = None,
    full_name: str | None = None,
    referrer_id: int | None = None,
) -> User:
    result = await session.execute(
        select(User).where(User.telegram_id == telegram_id)
    )
    user = result.scalar_one_or_none()

    if user is None:
        user = User(
            telegram_id=telegram_id,
            username=username,
            full_name=full_name,
            referrer_id=referrer_id,
            language="fa",
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
    else:
        # Update basic info
        if username and user.username != username:
            user.username = username
        if full_name and user.full_name != full_name:
            user.full_name = full_name
        await session.commit()

    return user


@router.message(CommandStart())
async def cmd_start(message: Message):
    args = message.text.split(maxsplit=1)
    referrer_id = None
    if len(args) > 1 and args[1].startswith("ref_"):
        try:
            referrer_id = int(args[1].replace("ref_", ""))
        except ValueError:
            pass

    async with async_session() as session:
        user = await get_or_create_user(
            session=session,
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            full_name=message.from_user.full_name,
            referrer_id=referrer_id if referrer_id != message.from_user.id else None,
        )

        if user.is_banned:
            await message.answer(get_text(user.language, "banned"))
            return

        # First time → ask language
        if user.language is None or not hasattr(user, "_welcomed"):
            await message.answer(
                get_text("fa", "choose_language"),
                reply_markup=language_keyboard(),
            )
            return

        text = get_text(user.language, "welcome", name=message.from_user.first_name or "")
        await message.answer(
            text,
            reply_markup=main_menu_keyboard(user.language),
            parse_mode="HTML",
        )


@router.callback_query(F.data.startswith("lang:"))
async def set_language(callback: CallbackQuery):
    lang = callback.data.split(":")[1]
    if lang not in ("fa", "en"):
        lang = "fa"

    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == callback.from_user.id)
        )
        user = result.scalar_one_or_none()
        if user:
            user.language = lang
            await session.commit()

    await callback.message.edit_text(get_text(lang, "language_set"))
    await callback.message.answer(
        get_text(lang, "welcome", name=callback.from_user.first_name or ""),
        reply_markup=main_menu_keyboard(lang),
        parse_mode="HTML",
    )
    await callback.answer()
