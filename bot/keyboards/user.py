from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from bot.locales import get_text


def main_menu_keyboard(lang: str = "fa") -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text=get_text(lang, "shop")),
                KeyboardButton(text=get_text(lang, "my_services")),
            ],
            [
                KeyboardButton(text=get_text(lang, "account_test")),
                KeyboardButton(text=get_text(lang, "wallet")),
            ],
            [
                KeyboardButton(text=get_text(lang, "referral")),
                KeyboardButton(text=get_text(lang, "support")),
            ],
            [
                KeyboardButton(text=get_text(lang, "settings")),
            ],
        ],
        resize_keyboard=True,
    )


def language_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="🇮🇷 فارسی", callback_data="lang:fa"),
                InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
            ]
        ]
    )


def payment_method_keyboard(lang: str = "fa") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=get_text(lang, "card_to_card"),
                    callback_data="pay:card"
                ),
            ],
            [
                InlineKeyboardButton(
                    text=get_text(lang, "online_payment"),
                    callback_data="pay:online"
                ),
            ],
            [
                InlineKeyboardButton(
                    text=get_text(lang, "cancel"),
                    callback_data="pay:cancel"
                ),
            ],
        ]
    )


def back_keyboard(lang: str = "fa") -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=get_text(lang, "back"))]],
        resize_keyboard=True,
    )
