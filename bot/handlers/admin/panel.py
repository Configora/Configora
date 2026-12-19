from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from sqlalchemy import select, func

from core.database.models import User, Plan, Service, Payment, PaymentStatus
from core.database.database import async_session
from core.config import settings

router = Router()


def is_admin(user_id: int) -> bool:
    return user_id in settings.admin_ids


@router.message(Command("admin"))
async def admin_panel(message: Message):
    if not is_admin(message.from_user.id):
        return

    async with async_session() as session:
        users_count = await session.scalar(select(func.count(User.id)))
        services_count = await session.scalar(select(func.count(Service.id)))
        pending_payments = await session.scalar(
            select(func.count(Payment.id)).where(Payment.status == PaymentStatus.PENDING.value)
        )
        plans_count = await session.scalar(
            select(func.count(Plan.id)).where(Plan.is_active == True)
        )

    text = (
        "🛠 <b>پنل ادمین Configora</b>\n\n"
        f"👥 کاربران: <b>{users_count or 0}</b>\n"
        f"📦 سرویس‌های فعال: <b>{services_count or 0}</b>\n"
        f"💳 پرداخت‌های در انتظار: <b>{pending_payments or 0}</b>\n"
        f"📋 پلن‌های فعال: <b>{plans_count or 0}</b>\n"
    )

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="💳 پرداخت‌های در انتظار", callback_data="admin:pending_payments"),
        ],
        [
            InlineKeyboardButton(text="📋 مدیریت پلن‌ها", callback_data="admin:plans"),
            InlineKeyboardButton(text="👥 کاربران", callback_data="admin:users"),
        ],
        [
            InlineKeyboardButton(text="📢 پیام همگانی", callback_data="admin:broadcast"),
        ],
    ])

    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")


@router.callback_query(F.data == "admin:pending_payments")
async def admin_pending_payments(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer()
        return

    async with async_session() as session:
        result = await session.execute(
            select(Payment)
            .where(Payment.status == PaymentStatus.PENDING.value)
            .order_by(Payment.created_at.desc())
            .limit(10)
        )
        payments = result.scalars().all()

    if not payments:
        await callback.message.answer("هیچ پرداخت در انتظاری وجود ندارد.")
        await callback.answer()
        return

    text = "💳 <b>پرداخت‌های در انتظار:</b>\n\n"
    for p in payments:
        text += f"• شناسه: <code>{p.id}</code> | مبلغ: {p.amount:,} | کاربر: {p.user_id}\n"

    await callback.message.answer(text, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data == "admin:plans")
async def admin_plans(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer()
        return

    async with async_session() as session:
        result = await session.execute(select(Plan).order_by(Plan.sort_order))
        plans = result.scalars().all()

    if not plans:
        await callback.message.answer("هیچ پلنی تعریف نشده است.")
        await callback.answer()
        return

    text = "📋 <b>لیست پلن‌ها:</b>\n\n"
    for plan in plans:
        status = "✅" if plan.is_active else "❌"
        text += f"{status} <b>{plan.name_fa}</b> | {plan.price:,} تومان | {plan.duration_days} روز\n"

    await callback.message.answer(text, parse_mode="HTML")
    await callback.answer()
