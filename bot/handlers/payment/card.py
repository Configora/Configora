from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from sqlalchemy import select

from core.database.models import User, Plan, Payment, PaymentStatus, PaymentMethod
from core.database.database import async_session
from core.config import settings
from bot.locales import get_text
from bot.keyboards.user import main_menu_keyboard
from bot.states import BuyState

router = Router()


@router.callback_query(F.data.startswith("pay:"))
async def handle_payment_method(callback: CallbackQuery, state: FSMContext):
    method = callback.data.split(":")[1]

    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == callback.from_user.id)
        )
        user = result.scalar_one_or_none()
        lang = user.language if user else "fa"

        if method == "cancel":
            await state.clear()
            await callback.message.edit_text(get_text(lang, "main_menu"))
            await callback.answer()
            return

        data = await state.get_data()
        plan_id = data.get("plan_id")

        if not plan_id:
            await callback.answer("Plan not selected", show_alert=True)
            return

        plan_result = await session.execute(
            select(Plan).where(Plan.id == plan_id)
        )
        plan = plan_result.scalar_one_or_none()
        if not plan:
            await callback.answer("Plan not found", show_alert=True)
            return

        if method == "card":
            # Create pending payment
            payment = Payment(
                user_id=user.id,
                plan_id=plan.id,
                amount=plan.price,
                method=PaymentMethod.CARD_TO_CARD.value,
                status=PaymentStatus.PENDING.value,
            )
            session.add(payment)
            await session.commit()
            await session.refresh(payment)

            await state.update_data(payment_id=payment.id)
            await state.set_state(BuyState.waiting_receipt)

            await callback.message.edit_text(get_text(lang, "send_receipt"))
            await callback.answer()

        elif method == "online":
            await callback.message.edit_text(
                "🌐 پرداخت آنلاین به زودی فعال می‌شود.\nOnline payment coming soon."
            )
            await callback.answer()


@router.message(BuyState.waiting_receipt, F.photo)
async def receive_receipt(message: Message, state: FSMContext, bot: Bot):
    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        user = result.scalar_one_or_none()
        lang = user.language if user else "fa"

        data = await state.get_data()
        payment_id = data.get("payment_id")

        if not payment_id:
            await state.clear()
            await message.answer(get_text(lang, "main_menu"), reply_markup=main_menu_keyboard(lang))
            return

        payment_result = await session.execute(
            select(Payment).where(Payment.id == payment_id)
        )
        payment = payment_result.scalar_one_or_none()

        if not payment:
            await state.clear()
            return

        # Save receipt file_id
        photo = message.photo[-1]
        payment.receipt_file_id = photo.file_id
        await session.commit()

        await state.clear()
        await message.answer(
            get_text(lang, "payment_pending"),
            reply_markup=main_menu_keyboard(lang),
        )

        # Notify admins
        caption = (
            f"💳 پرداخت جدید\n\n"
            f"کاربر: {user.full_name or user.username or user.telegram_id}\n"
            f"آیدی: <code>{user.telegram_id}</code>\n"
            f"مبلغ: {payment.amount:,} تومان\n"
            f"شناسه پرداخت: {payment.id}"
        )

        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        admin_kb = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ تایید", callback_data=f"admin_pay:approve:{payment.id}"),
                InlineKeyboardButton(text="❌ رد", callback_data=f"admin_pay:reject:{payment.id}"),
            ]
        ])

        for admin_id in settings.admin_ids:
            try:
                await bot.send_photo(
                    chat_id=admin_id,
                    photo=photo.file_id,
                    caption=caption,
                    reply_markup=admin_kb,
                    parse_mode="HTML",
                )
            except Exception:
                pass


@router.message(BuyState.waiting_receipt)
async def receipt_not_photo(message: Message, state: FSMContext):
    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        user = result.scalar_one_or_none()
        lang = user.language if user else "fa"

        if message.text in ["🔙 بازگشت", "🔙 Back", "❌ انصراف", "❌ Cancel"]:
            await state.clear()
            await message.answer(
                get_text(lang, "main_menu"),
                reply_markup=main_menu_keyboard(lang),
            )
            return

        await message.answer(get_text(lang, "send_receipt"))
