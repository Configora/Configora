from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import select

from core.database.models import User, Ticket
from core.database.database import async_session
from bot.locales import get_text
from bot.keyboards.user import main_menu_keyboard, back_keyboard

router = Router()


class SupportState(StatesGroup):
    waiting_message = State()


@router.message(F.text.in_(["🎫 پشتیبانی", "🎫 Support"]))
async def support_start(message: Message, state: FSMContext):
    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        user = result.scalar_one_or_none()
        lang = user.language if user else "fa"

        if user and user.is_banned:
            await message.answer(get_text(lang, "banned"))
            return

        await state.set_state(SupportState.waiting_message)
        await message.answer(
            get_text(lang, "support_start"),
            reply_markup=back_keyboard(lang),
        )


@router.message(SupportState.waiting_message)
async def support_receive(message: Message, state: FSMContext):
    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        user = result.scalar_one_or_none()
        lang = user.language if user else "fa"

        # Cancel
        if message.text in ["🔙 بازگشت", "🔙 Back"]:
            await state.clear()
            await message.answer(
                get_text(lang, "main_menu"),
                reply_markup=main_menu_keyboard(lang),
            )
            return

        if not user:
            await state.clear()
            return

        ticket = Ticket(
            user_id=user.id,
            subject="Support Ticket",
            message=message.text or "",
            status="open",
        )
        session.add(ticket)
        await session.commit()

        await state.clear()
        await message.answer(
            get_text(lang, "ticket_sent"),
            reply_markup=main_menu_keyboard(lang),
        )

        # TODO: Notify admins
