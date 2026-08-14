import os
import logging
from pathlib import Path

from aiohttp import web
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiogram.client.default import DefaultBotProperties

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------- Config (all from environment variables, set these in Railway) ----------
BOT_TOKEN = os.environ["BOT_TOKEN"]                       # from @BotFather
PUBLIC_URL = os.environ["PUBLIC_URL"].rstrip("/")          # e.g. https://your-app.up.railway.app
WEBHOOK_PATH = "/webhook"
WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET", "change-me-secret")
PORT = int(os.environ.get("PORT", 8080))

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)

# Telegram Bot API only allows downloading files up to 20 MB via getFile.
# Larger files will raise an error unless you run your own Local Bot API Server.
MAX_TELEGRAM_DOWNLOAD_MB = 20

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
dp = Dispatcher()


@dp.message(F.text == "/start")
async def start_handler(message: Message):
    await message.answer(
        "سلام! یه ویدیو یا فایل ویدیویی برام بفرست تا لینک دانلود مستقیمش رو بهت بدم.\n\n"
        f"توجه: به دلیل محدودیت تلگرام، فقط فایل‌های تا {MAX_TELEGRAM_DOWNLOAD_MB} مگابایت پشتیبانی میشن."
    )


@dp.message(F.video | F.document)
async def video_handler(message: Message):
    file_obj = message.video or message.document

    if file_obj.file_size and file_obj.file_size > MAX_TELEGRAM_DOWNLOAD_MB * 1024 * 1024:
        await message.reply(
            f"⚠️ این فایل بزرگ‌تر از {MAX_TELEGRAM_DOWNLOAD_MB} مگابایته و تلگرام اجازه‌ی "
            "دانلود مستقیمش رو با Bot API عادی نمی‌ده. برای فایل‌های بزرگ‌تر باید از "
            "Local Bot API Server استفاده کرد (به README پروژه نگاه کن)."
        )
        return

    status_msg = await message.reply("در حال دریافت فایل... ⏳")

    try:
        file_id = file_obj.file_id
        tg_file = await bot.get_file(file_id)

        # keep original extension if we have a file name, otherwise default to .mp4
        original_name = getattr(file_obj, "file_name", None)
        ext = Path(original_name).suffix if original_name else ".mp4"
        safe_name = f"{file_id}{ext}"
        dest_path = DOWNLOAD_DIR / safe_name

        await bot.download_file(tg_file.file_path, destination=dest_path)

        download_link = f"{PUBLIC_URL}/files/{safe_name}"
        await status_msg.edit_text(f"✅ لینک دانلود شما آماده شد:\n{download_link}")

    except Exception as e:
        logger.exception("Failed to process file")
        await status_msg.edit_text(f"❌ خطا در پردازش فایل: {e}")


@dp.message()
async def fallback_handler(message: Message):
    await message.answer("لطفاً یه ویدیو یا فایل ویدیویی برام بفرست 🎬")


# ---------------------- Web server (webhook + static file serving) ----------------------

async def on_startup(app: web.Application):
    webhook_url = f"{PUBLIC_URL}{WEBHOOK_PATH}"
    await bot.set_webhook(webhook_url, secret_token=WEBHOOK_SECRET, drop_pending_updates=True)
    logger.info("Webhook set to %s", webhook_url)


async def on_shutdown(app: web.Application):
    await bot.delete_webhook()
    await bot.session.close()


def create_app() -> web.Application:
    app = web.Application()

    # Serve downloaded videos as static files -> https://.../files/<filename>
    app.router.add_static("/files/", path=str(DOWNLOAD_DIR), show_index=False)

    # Simple health check for Railway
    async def health(request):
        return web.Response(text="OK")

    app.router.add_get("/", health)

    SimpleRequestHandler(dispatcher=dp, bot=bot, secret_token=WEBHOOK_SECRET).register(
        app, path=WEBHOOK_PATH
    )
    setup_application(app, dp, bot=bot)

    app.on_startup.append(on_startup)
    app.on_shutdown.append(on_shutdown)
    return app


if __name__ == "__main__":
    web.run_app(create_app(), host="0.0.0.0", port=PORT)
