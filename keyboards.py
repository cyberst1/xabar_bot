"""
Xabar Bot — Klaviatura (tugmalar) moduli.
"""
from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardRemove,
)


# ---------- MIJOZ KLAVIATURALARI ----------

def contact_keyboard() -> ReplyKeyboardMarkup:
    """Telefon raqamni yuborish uchun tugma."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(
                text="📞 Telefon raqamni yuborish",
                request_contact=True,
            )],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Mijozning asosiy menyusi."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="✍️ Xabar yozish")],
            [
                KeyboardButton(text="ℹ️ Biz haqimizda"),
                KeyboardButton(text="📍 Kontakt"),
            ],
        ],
        resize_keyboard=True,
    )


def remove_keyboard() -> ReplyKeyboardRemove:
    """Klaviaturani olib tashlash."""
    return ReplyKeyboardRemove()


# ---------- ADMIN INLINE TUGMALARI ----------

def admin_message_actions(user_id: int) -> InlineKeyboardMarkup:
    """
    Admin chatiga forward qilingan xabar ostidagi tugmalar.
    Adminlar shu yerdan mijozni bloklashlari yoki ma'lumot olishlari mumkin.
    """
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🚫 Bloklash",
                    callback_data=f"block:{user_id}",
                ),
                InlineKeyboardButton(
                    text="✅ Blokdan chiqarish",
                    callback_data=f"unblock:{user_id}",
                ),
            ],
            [
                InlineKeyboardButton(
                    text="👤 Mijoz haqida ma'lumot",
                    callback_data=f"info:{user_id}",
                ),
            ],
        ]
    )
