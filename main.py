import asyncio
import logging
import os
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from handlers import start, buyer, seller, admin

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

async def main():
    token = os.getenv("BOT_TOKEN")
    if not token or token == "your_bot_token_here":
        logger.error("❌ BOT_TOKEN topilmadi! .env faylini tekshiring.")
        return

    bot = Bot(token=token)
    dp  = Dispatcher(storage=MemoryStorage())

    dp.include_router(start.router)
    dp.include_router(buyer.router)
    dp.include_router(seller.router)
    dp.include_router(admin.router)

    logger.info("🤖 Bozor.uz boti ishga tushdi! (Xaridor + Sotuvchi + Admin)")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
