from aiogram import Router, F
from aiogram.types import Message
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from core.database.models import User, Service, Plan
from core.database.database import async_session
from bot.locales import get_text
from bot.keyboards.user import main_menu_keyboard

router = Router()


@router.message(F.text.in_(["📦 سرویس‌های من", "📦 My Services"]))
async def my_services(message: Message):
    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        user = result.scalar_one_or_none()
        lang = user.language if user else "fa"

        if not user:
            await message.answer(get_text(lang, "no_services"))
            return

        if user.is_banned:
            await message.answer(get_text(lang, "banned"))
            return

        services_result = await session.execute(
            select(Service)
            .where(Service.user_id == user.id)
            .options(selectinload(Service.plan))
            .order_by(Service.created_at.desc())
        )
        services = services_result.scalars().all()

        if not services:
            await message.answer(get_text(lang, "no_services"))
            return

        for service in services:
            plan_name = ""
            if service.plan:
                plan_name = service.plan.name_fa if lang == "fa" else service.plan.name_en

            expire = service.expire_at.strftime("%Y-%m-%d") if service.expire_at else "-"
            status = service.status

            text = get_text(
                lang,
                "service_info",
                name=plan_name or service.panel_username or "-",
                status=status,
                expire=expire,
                traffic="-",  # later from panel
            )
            if service.config_url:
                text += f"\n\n🔗 <code>{service.config_url}</code>"

            await message.answer(text, parse_mode="HTML")
