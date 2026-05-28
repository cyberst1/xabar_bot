"""
Xabar Bot — Administrator handlerlari.

Adminlar qila oladigan amallar:
  /start            — admin uchun yo'riqnoma
  /stats            — bot statistikasi (mijozlar soni)
  /broadcast        — barcha mijozlarga e'lon yuborish (reply qilingan xabardan)
  Reply qilish      — mijoz xabariga javob yozish (mijozga yetkaziladi)
  Inline tugmalar   — bloklash, blokdan chiqarish, mijoz haqida ma'lumot

Bu router butunligicha admin-only. Filter bot.py'da admin_router ulanishidan
oldin `admin_router.message.filter(...)` orqali o'rnatiladi.
"""
import logging
from aiogram import Router, F, Bot
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, CallbackQuery

from config import Config
from database import Database

logger = logging.getLogger(__name__)
admin_router = Router(name="admin")


# ---------------- /start admin uchun ----------------

@admin_router.message(CommandStart())
async def admin_start(message: Message) -> None:
    await message.answer(
        "👮 <b>Administrator paneli</b>\n\n"
        "Mijozlardan kelgan xabarlar shu chatga yuboriladi.\n"
        "Mijozga javob berish uchun uning xabariga <b>Reply</b> qiling.\n\n"
        "<b>Buyruqlar:</b>\n"
        "• /stats — statistika\n"
        "• /broadcast — e'lon yuborish "
        "(yubormoqchi bo'lgan xabarga reply qilib /broadcast yozing)\n\n"
        "<b>Mijoz xabari ostidagi tugmalar:</b>\n"
        "• 🚫 Bloklash — mijozni bloklash\n"
        "• ✅ Blokdan chiqarish\n"
        "• 👤 Mijoz haqida ma'lumot"
    )


# ---------------- /stats ----------------

@admin_router.message(Command("stats"))
async def cmd_stats(message: Message, db: Database, config: Config) -> None:
    total = await db.count_users()
    await message.answer(
        f"📊 <b>Statistika</b>\n\n"
        f"👥 Jami mijozlar: <b>{total}</b>\n"
        f"👮 Adminlar: <b>{len(config.admin_ids)}</b>"
    )


# ---------------- /broadcast (reply qilingan xabarni hammaga) ----------------

@admin_router.message(Command("broadcast"))
async def cmd_broadcast(message: Message, bot: Bot, db: Database) -> None:
    if not message.reply_to_message:
        await message.answer(
            "⚠️ E'lon yuborish uchun avval yubormoqchi bo'lgan xabarga "
            "<b>Reply</b> qiling, so'ng /broadcast deb yozing."
        )
        return

    user_ids = await db.all_user_ids()
    if not user_ids:
        await message.answer("📭 Hozircha mijozlar yo'q.")
        return

    status = await message.answer(
        f"📤 E'lon yuborilmoqda... 0 / {len(user_ids)}"
    )

    success = 0
    failed = 0
    for i, uid in enumerate(user_ids, 1):
        try:
            await bot.copy_message(
                chat_id=uid,
                from_chat_id=message.chat.id,
                message_id=message.reply_to_message.message_id,
            )
            success += 1
        except Exception as e:
            failed += 1
            logger.warning("Broadcast xato (uid=%s): %s", uid, e)

        # Har 25 ta xabardan keyin progressni yangilash
        if i % 25 == 0:
            try:
                await status.edit_text(
                    f"📤 E'lon yuborilmoqda... {i} / {len(user_ids)}"
                )
            except Exception:
                pass

    await status.edit_text(
        f"✅ <b>E'lon yakunlandi</b>\n\n"
        f"• Yuborildi: <b>{success}</b>\n"
        f"• Xato: <b>{failed}</b>"
    )


# ---------------- ADMIN REPLY → MIJOZGA ----------------

@admin_router.message(F.reply_to_message)
async def admin_reply_to_user(
    message: Message, bot: Bot, db: Database
) -> None:
    """
    Admin biror xabarga reply qilganda — agar reply qilingan xabar
    mijozdan kelgan xabar bo'lsa, javobni mijozga yuboramiz.
    Aks holda — e'tibor bermaymiz (admin shunchaki reply qilgan).
    """
    link = await db.find_user_by_admin_message(
        admin_chat_id=message.chat.id,
        admin_chat_message_id=message.reply_to_message.message_id,
    )
    if not link:
        return  # mijoz xabariga reply emas

    user_id, user_message_id = link

    if await db.is_blocked(user_id):
        await message.reply(
            "⛔️ Bu mijoz bloklangan. Avval blokdan chiqaring."
        )
        return

    try:
        await bot.copy_message(
            chat_id=user_id,
            from_chat_id=message.chat.id,
            message_id=message.message_id,
            reply_to_message_id=user_message_id,
        )
        await message.reply("✅ Javob mijozga yetkazildi.")
    except Exception as e:
        logger.exception("Mijozga javob yuborishda xato: %s", e)
        await message.reply(
            f"❌ Javob yuborilmadi.\n<code>{e}</code>\n\n"
            "Mijoz botni bloklagan yoki chatni o'chirgan bo'lishi mumkin."
        )


# ---------------- INLINE TUGMALAR ----------------

@admin_router.callback_query(F.data.startswith("block:"))
async def cb_block(call: CallbackQuery, db: Database) -> None:
    user_id = int(call.data.split(":", 1)[1])
    await db.block_user(user_id)
    await call.answer("Mijoz bloklandi.", show_alert=False)
    await call.message.reply(f"🚫 Mijoz <code>{user_id}</code> bloklandi.")


@admin_router.callback_query(F.data.startswith("unblock:"))
async def cb_unblock(call: CallbackQuery, db: Database) -> None:
    user_id = int(call.data.split(":", 1)[1])
    await db.unblock_user(user_id)
    await call.answer("Mijoz blokdan chiqarildi.", show_alert=False)
    await call.message.reply(f"✅ Mijoz <code>{user_id}</code> blokdan chiqarildi.")


@admin_router.callback_query(F.data.startswith("info:"))
async def cb_info(call: CallbackQuery, db: Database) -> None:
    user_id = int(call.data.split(":", 1)[1])
    user = await db.get_user(user_id)
    if not user:
        await call.answer("Mijoz topilmadi.", show_alert=True)
        return

    blocked_str = "🚫 Ha" if user.get("is_blocked") else "✅ Yo'q"
    username = f"@{user['username']}" if user.get("username") else "—"
    phone = user.get("phone") or "—"

    text = (
        f"👤 <b>Mijoz haqida ma'lumot</b>\n\n"
        f"🆔 ID: <code>{user['user_id']}</code>\n"
        f"👤 Ism: <b>{user.get('full_name') or '—'}</b>\n"
        f"🔗 Username: {username}\n"
        f"📞 Telefon: <code>{phone}</code>\n"
        f"⛔️ Bloklangan: {blocked_str}\n"
        f"🕐 Ro'yxatdan o'tgan: <code>{user.get('created_at')}</code>"
    )
    await call.message.reply(text)
    await call.answer()
