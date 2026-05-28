"""
Xabar Bot — Mijoz handlerlari.

Mijoz qila oladigan amallar:
  /start             — Botni ishga tushirish va telefon raqamni so'rash
  "✍️ Xabar yozish"  — Yo'riqnoma ko'rsatish
  "ℹ️ Biz haqimizda" — Kompaniya haqida
  "📍 Kontakt"       — Aloqa ma'lumotlari
  Har qanday matn/foto/video/audio/hujjat — adminlarga yetkaziladi
"""
import logging
from aiogram import Router, F, Bot
from aiogram.filters import CommandStart
from aiogram.types import Message, ContentType

from config import Config
from database import Database
from keyboards import contact_keyboard, main_menu_keyboard

logger = logging.getLogger(__name__)
user_router = Router(name="user")


# --- Filterlar: /start dan boshqa hamma narsa, faqat shaxsiy chatdan ---
# (Adminning bot bilan shaxsiy chati ham bor — uni ajratish uchun
#  asosiy bot.py'da admin_router birinchi ulanadi.)


WELCOME_TEXT = (
    "👋 Assalomu alaykum, <b>{name}</b>!\n\n"
    "🤖 <b>Xabar bot</b>ga xush kelibsiz.\n"
    "Bu bot orqali siz bizning call-center xodimlarimizga "
    "to'g'ridan-to'g'ri murojaat qilishingiz mumkin.\n\n"
    "📞 Iltimos, biz bilan tezroq bog'lanishimiz uchun "
    "telefon raqamingizni yuboring."
)

AFTER_PHONE_TEXT = (
    "✅ Rahmat! Telefon raqamingiz qabul qilindi.\n\n"
    "Endi siz bizga istalgan savol yoki murojaatingizni yozishingiz mumkin. "
    "Bizning operatorlarimiz tez orada javob berishadi.\n\n"
    "✍️ Xabarni shu yerga yozing va yuboring."
)

ABOUT_TEXT = (
    "ℹ️ <b>Biz haqimizda</b>\n\n"
    "Biz — mijozlarimiz uchun ishonchli xizmat ko'rsatuvchi kompaniyamiz. "
    "Sizning har bir murojaatingiz biz uchun muhim.\n\n"
    "🕐 <b>Ish vaqti:</b> Dushanba–Shanba, 09:00–18:00\n"
    "🌐 <b>Veb-sayt:</b> example.uz"
)

CONTACT_TEXT = (
    "📍 <b>Aloqa ma'lumotlari</b>\n\n"
    "📞 Telefon: +998 (XX) XXX-XX-XX\n"
    "📧 Email: info@example.uz\n"
    "🏢 Manzil: Toshkent shahri, Mustaqillik ko'chasi, 1-uy"
)

WRITE_INSTRUCTION_TEXT = (
    "✍️ Marhamat, savolingiz yoki murojaatingizni shu yerga yozing.\n\n"
    "Siz <b>matn</b>, <b>rasm</b>, <b>video</b>, <b>ovozli xabar</b> "
    "yoki <b>hujjat</b> yuborishingiz mumkin. "
    "Operatorlarimiz tez orada javob berishadi."
)

BLOCKED_TEXT = (
    "⛔️ Kechirasiz, sizning akkauntingiz administrator tomonidan "
    "vaqtinchalik bloklangan. Qo'shimcha ma'lumot uchun "
    "biz bilan boshqa kanal orqali bog'laning."
)


@user_router.message(CommandStart())
async def cmd_start(message: Message, db: Database) -> None:
    """/start buyrug'i — ro'yxatga olish va salomlashish."""
    user = message.from_user
    full_name = user.full_name or "Mijoz"

    await db.add_user(
        user_id=user.id,
        username=user.username,
        full_name=full_name,
    )

    if await db.is_blocked(user.id):
        await message.answer(BLOCKED_TEXT)
        return

    existing = await db.get_user(user.id)
    if existing and existing.get("phone"):
        # Allaqachon telefon yuborgan
        await message.answer(
            f"👋 Qaytib kelganingizdan xursandmiz, <b>{full_name}</b>!\n\n"
            "Savolingizni shu yerga yozing — operatorlarimiz tez orada javob berishadi.",
            reply_markup=main_menu_keyboard(),
        )
    else:
        await message.answer(
            WELCOME_TEXT.format(name=full_name),
            reply_markup=contact_keyboard(),
        )


@user_router.message(F.contact)
async def on_contact(message: Message, db: Database) -> None:
    """Mijoz telefon raqamini yuborganda."""
    contact = message.contact
    if contact.user_id != message.from_user.id:
        await message.answer(
            "⚠️ Iltimos, <b>o'zingizning</b> telefon raqamingizni yuboring."
        )
        return

    await db.set_phone(message.from_user.id, contact.phone_number)
    await message.answer(AFTER_PHONE_TEXT, reply_markup=main_menu_keyboard())


@user_router.message(F.text == "ℹ️ Biz haqimizda")
async def on_about(message: Message) -> None:
    await message.answer(ABOUT_TEXT)


@user_router.message(F.text == "📍 Kontakt")
async def on_contact_btn(message: Message) -> None:
    await message.answer(CONTACT_TEXT)


@user_router.message(F.text == "✍️ Xabar yozish")
async def on_write_btn(message: Message) -> None:
    await message.answer(WRITE_INSTRUCTION_TEXT)


# Mijozning ixtiyoriy xabari (matn, foto, video, audio, hujjat, ovoz, sticker)
ALLOWED_CONTENT = {
    ContentType.TEXT,
    ContentType.PHOTO,
    ContentType.VIDEO,
    ContentType.VOICE,
    ContentType.AUDIO,
    ContentType.DOCUMENT,
    ContentType.STICKER,
    ContentType.VIDEO_NOTE,
    ContentType.LOCATION,
}


@user_router.message(F.content_type.in_(ALLOWED_CONTENT))
async def on_user_message(
    message: Message,
    bot: Bot,
    db: Database,
    config: Config,
) -> None:
    """
    Mijozning xabarini barcha adminlarga yuborish.
    Adminlar shu xabarga "Reply" qilib javob bera olishadi.
    """
    user = message.from_user

    # Bloklangan mijozni filtrlash
    if await db.is_blocked(user.id):
        await message.answer(BLOCKED_TEXT)
        return

    # Mijoz hali ro'yxatdan o'tmagan bo'lsa
    user_data = await db.get_user(user.id)
    if not user_data:
        await db.add_user(user.id, user.username, user.full_name or "Mijoz")

    # Mijoz haqida sarlavha (har bir admin xabar oldidan)
    username_part = f"@{user.username}" if user.username else "username yo'q"
    phone_part = (
        f"📞 <code>{user_data['phone']}</code>"
        if user_data and user_data.get("phone")
        else "📞 telefon yo'q"
    )
    header = (
        f"📩 <b>Yangi xabar</b>\n"
        f"👤 <b>{user.full_name}</b> ({username_part})\n"
        f"🆔 <code>{user.id}</code>\n"
        f"{phone_part}"
    )

    # Inline tugmalar (bloklash / info)
    from keyboards import admin_message_actions
    kb = admin_message_actions(user.id)

    # Har bir admin chatiga yuborish
    sent_to_any = False
    for admin_id in config.admin_ids:
        try:
            # 1. Avval sarlavhani yuboramiz (kim yozayapti)
            await bot.send_message(admin_id, header, reply_markup=kb)

            # 2. Mijoz xabarini copy qilamiz (forward emas — anonim ko'rinmasin)
            sent = await bot.copy_message(
                chat_id=admin_id,
                from_chat_id=message.chat.id,
                message_id=message.message_id,
            )

            # 3. Admin reply qilganda mijozni topish uchun bog'liqlikni saqlaymiz
            await db.save_message_link(
                user_id=user.id,
                user_message_id=message.message_id,
                admin_chat_id=admin_id,
                admin_chat_message_id=sent.message_id,
            )
            sent_to_any = True
        except Exception as e:
            logger.exception(
                "Adminga xabar yuborishda xato (admin_id=%s): %s", admin_id, e
            )

    if sent_to_any:
        await message.answer(
            "✅ Xabaringiz qabul qilindi. Operator tez orada javob beradi."
        )
    else:
        await message.answer(
            "⚠️ Texnik nosozlik. Iltimos, biroz keyin qayta urinib ko'ring."
        )
