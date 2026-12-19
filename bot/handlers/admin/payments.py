from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery
from sqlalchemy import select
from sqlalchemy.orm import selectinload
import uuid

from core.database.models import User, Plan, Payment, Service, PaymentStatus, ServiceStatus
from core.database.database import async_session
from core.panels.manager import panel_manager
from core.utils import calculate_expire_date
from bot.locales import get_text
from core.config import settings

router = Router()


@router.callback_query(F.data.startswith("admin_pay:"))
async def admin_payment_action(callback: CallbackQuery, bot: Bot):
    parts = callback.data.split(":")
    if len(parts) != 3:
        await callback.answer()
        return

    action = parts[1]
    payment_id = int(parts[2])

    # Only admins
    if callback.from_user.id not in settings.admin_ids:
        await callback.answer("Unauthorized", show_alert=True)
        return

    async with async_session() as session:
        result = await session.execute(
            select(Payment)
            .where(Payment.id == payment_id)
            .options(selectinload(Payment.user))
        )
        payment = result.scalar_one_or_none()

        if not payment:
            await callback.answer("Payment not found", show_alert=True)
            return

        if payment.status != PaymentStatus.PENDING.value:
            await callback.answer("Already processed", show_alert=True)
            return

        user = payment.user
        lang = user.language if user else "fa"

        plan_result = await session.execute(
            select(Plan).where(Plan.id == payment.plan_id)
        )
        plan = plan_result.scalar_one_or_none()

        if action == "approve":
            payment.status = PaymentStatus.APPROVED.value
            await session.commit()

            # Create user on panel
            config_url = None
            panel_username = None

            panel = panel_manager.get(plan.panel_name if plan else "pasargad")
            if panel and plan:
                try:
                    panel_username = f"cfg_{user.telegram_id}_{uuid.uuid4().hex[:6]}"
                    panel_user = await panel.create_user(
                        username=panel_username,
                        traffic_gb=plan.traffic_gb,
                        duration_days=plan.duration_days,
                        note=f"Configora user {user.telegram_id}",
                    )
                    config_url = panel_user.config_url
                    panel_username = panel_user.username
                except Exception as e:
                    config_url = f"Error creating config: {e}"

            # Save service
            service = Service(
                user_id=user.id,
                plan_id=plan.id if plan else payment.plan_id,
                panel_username=panel_username,
                config_url=config_url,
                status=ServiceStatus.ACTIVE.value,
                expire_at=calculate_expire_date(plan.duration_days if plan else 30),
            )
            session.add(service)
            await session.commit()

            # Notify user
            try:
                text = get_text(lang, "payment_approved", config=config_url or "-")
                await bot.send_message(user.telegram_id, text, parse_mode="HTML")
            except Exception:
                pass

            await callback.message.edit_caption(
                caption=(callback.message.caption or "") + "\n\n✅ تایید شد",
            )
            await callback.answer("Approved")

        elif action == "reject":
            payment.status = PaymentStatus.REJECTED.value
            await session.commit()

            try:
                text = get_text(lang, "payment_rejected", reason="-")
                await bot.send_message(user.telegram_id, text)
            except Exception:
                pass

            await callback.message.edit_caption(
                caption=(callback.message.caption or "") + "\n\n❌ رد شد",
            )
            await callback.answer("Rejected")
