"""
Xabar Bot — Asosiy ishga tushirish fayli.

Ishga tushirish:
    python bot.py

Bot uzun-polling rejimida ishlaydi (long polling). Webhook kerak emas.
"""
import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import load_config
from database import Database
from handlers import user_router, admin_router


async def main() -> None:
    # Loglashni sozlash
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        stream=sys.stdout,
    )
    logger = logging.getLogger("xabar_bot")

    # 1) Konfiguratsiyani yuklash
    try:
        config = load_config()
    except ValueError as e:
        logger.error("Konfiguratsiya xatosi: %s", e)
        sys.exit(1)

    # 2) Ma'lumotlar bazasini ishga tushirish
    db = Database(config.db_name)
    await db.init()
    logger.info("Ma'lumotlar bazasi tayyor: %s", config.db_name)

    # 3) Bot va Dispatcher
    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()

    # Har bir handlerga db va config ni avtomatik uzatish (DI)
    dp["db"] = db
    dp["config"] = config

    # 4) Router-level filter:
    #    admin_router faqat admin foydalanuvchilarga ishlaydi.
    #    Mijoz xabarlari user_router'ga tushadi.
    admin_ids = set(config.admin_ids)
    admin_router.message.filter(F.from_user.id.in_(admin_ids))
    admin_router.callback_query.filter(F.from_user.id.in_(admin_ids))

    # 5) Routerlarni ulash — admin birinchi, chunki u o'ziga tegishli
    #    xabarlarni ushlab qoladi va user_router'ga o'tmaydi.
    dp.include_router(admin_router)
    dp.include_router(user_router)

    # 6) Botni ishga tushirish
    bot_info = await bot.get_me()
    logger.info(
        "Bot ishga tushdi: @%s (id=%s). Adminlar: %s",
        bot_info.username, bot_info.id, config.admin_ids,
    )

    try:
        # Eski yangilanishlarni tashlab yuborish (faqat ishga tushgandagi yangilarni qabul qilish)
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        logger.info("Bot to'xtatildi.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("\n👋 Bot to'xtatildi.")
