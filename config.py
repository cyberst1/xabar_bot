"""
Xabar Bot — konfiguratsiya moduli.
.env faylidan sozlamalarni o'qib oladi.
"""
import os
from dataclasses import dataclass
from dotenv import load_dotenv

# .env faylini yuklash
load_dotenv()


@dataclass
class Config:
    """Bot sozlamalari."""
    bot_token: str
    admin_ids: list[int]
    db_name: str


def load_config() -> Config:
    """Konfiguratsiyani .env faylidan yuklash."""
    bot_token = os.getenv("BOT_TOKEN", "").strip()
    if not bot_token:
        raise ValueError(
            "BOT_TOKEN topilmadi! .env faylida BOT_TOKEN ni belgilang."
        )

    admin_ids_raw = os.getenv("ADMIN_IDS", "").strip()
    if not admin_ids_raw:
        raise ValueError(
            "ADMIN_IDS topilmadi! .env faylida kamida bitta admin ID belgilang."
        )

    try:
        admin_ids = [
            int(x.strip()) for x in admin_ids_raw.split(",") if x.strip()
        ]
    except ValueError:
        raise ValueError(
            "ADMIN_IDS noto'g'ri formatda. Faqat raqamlar, vergul bilan ajrating."
        )

    if not admin_ids:
        raise ValueError("Kamida bitta admin ID kerak.")

    db_name = os.getenv("DB_NAME", "xabar_bot.db").strip()

    return Config(
        bot_token=bot_token,
        admin_ids=admin_ids,
        db_name=db_name,
    )
