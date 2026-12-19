from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy import select

from core.database.models import User, Plan
from core.database.database import async_session
from core.utils import format_price, format_traffic, format_days
from bot.locales import get_text
from bot.keyboards.user import payment_method_keyboard, main_menu_keyboard

router = Router()


@router.message(F.text.in_(["🛒 خرید سرویس", "🛒 Buy Service"]))
async def show_plans(message: Message):
    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        user = result.scalar_one_or_none()
        lang = user.language if user else "fa"

        if user and user.is_banned:
            await message.answer(get_text(lang, "banned"))
            return

        plans_result = await session.execute(
            select(Plan).where(Plan.is_active == True).order_by(Plan.sort_order, Plan.price)
        )
        plans = plans_result.scalars().all()

        if not plans:
            await message.answer(get_text(lang, "no_plans"))
            return

        buttons = []
        for plan in plans:
            name = plan.name_fa if lang == "fa" else plan.name_en
            price = format_price(plan.price, lang)
            btn_text = f"{name} | {price}"
            buttons.append([
                InlineKeyboardButton(
                    text=btn_text,
                    callback_data=f"plan:{plan.id}"
                )
            ])

        buttons.append([
            InlineKeyboardButton(
                text=get_text(lang, "cancel"),
                callback_data="plan:cancel"
            )
        ])

        keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
        await message.answer(get_text(lang, "select_plan"), reply_markup=keyboard)


@router.callback_query(F.data.startswith("plan:"))
async def select_plan(callback: CallbackQuery):
    plan_id = callback.data.split(":")[1]

    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == callback.from_user.id)
        )
        user = result.scalar_one_or_none()
        lang = user.language if user else "fa"

        if plan_id == "cancel":
            await callback.message.edit_text(get_text(lang, "main_menu"))
            await callback.answer()
            return

        plan_result = await session.execute(
            select(Plan).where(Plan.id == int(plan_id), Plan.is_active == True)
        )
        plan = plan_result.scalar_one_or_none()

        if not plan:
            await callback.answer("Plan not found", show_alert=True)
            return

        name = plan.name_fa if lang == "fa" else plan.name_en
        description = (plan.description_fa if lang == "fa" else plan.description_en) or ""
        price = format_price(plan.price, lang)
        duration = format_days(plan.duration_days, lang)
        traffic = format_traffic(plan.traffic_gb, lang)

        text = get_text(
            lang,
            "plan_info",
            name=name,
            price=price,
            duration=duration,
            traffic=traffic,
            description=description,
        )

        await callback.message.edit_text(
            text,
            reply_markup=payment_method_keyboard(lang),
            parse_mode="HTML",
        )
        # Store selected plan in callback message for next step (simple way)
        # In production we can use FSM
        await callback.answer()


@router.callback_query(F.data.startswith("pay:"))
async def select_payment_method(callback: CallbackQuery):
    method = callback.data.split(":")[1]

    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == callback.from_user.id)
        )
        user = result.scalar_one_or_none()
        lang = user.language if user else "fa"

        if method == "cancel":
            await callback.message.edit_text(get_text(lang, "main_menu"))
            await callback.answer()
            return

        if method == "card":
            await callback.message.edit_text(get_text(lang, "send_receipt"))
            # TODO: set user state to waiting for receipt + selected plan
        elif method == "online":
            await callback.message.edit_text(
                "🌐 پرداخت آنلاین به زودی فعال می‌شود.\nOnline payment coming soon."
            )

        await callback.answer()
