from datetime import datetime, timedelta
from typing import Optional


def calculate_expire_date(days: int) -> datetime:
    return datetime.utcnow() + timedelta(days=days)


def format_price(amount: int, lang: str = "fa") -> str:
    if lang == "fa":
        return f"{amount:,} تومان".replace(",", "،")
    return f"{amount:,} Tomans"


def format_traffic(gb: Optional[float], lang: str = "fa") -> str:
    if gb is None:
        return "نامحدود" if lang == "fa" else "Unlimited"
    if lang == "fa":
        return f"{gb} گیگابایت"
    return f"{gb} GB"


def format_days(days: int, lang: str = "fa") -> str:
    if lang == "fa":
        return f"{days} روز"
    return f"{days} days"
