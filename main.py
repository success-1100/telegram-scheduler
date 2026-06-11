import logging
import os
from datetime import time as dtime
from zoneinfo import ZoneInfo

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# ===== إعدادات من متغيرات البيئة =====
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
TARGET_CHAT_ID_RAW = os.getenv("TARGET_CHAT_ID", "").strip()
MESSAGE_TEXT = os.getenv("MESSAGE_TEXT", "مرحبا 👋").strip()
SEND_TIME = os.getenv("SEND_TIME", "20:00").strip()  # بصيغة HH:MM
TIMEZONE = os.getenv("TIMEZONE", "Asia/Baghdad").strip()


def require_env() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is missing")
    if not TARGET_CHAT_ID_RAW:
        raise RuntimeError("TARGET_CHAT_ID is missing")
    try:
        int(TARGET_CHAT_ID_RAW)
    except ValueError as exc:
        raise RuntimeError("TARGET_CHAT_ID must be a number") from exc


TARGET_CHAT_ID = int(TARGET_CHAT_ID_RAW)


def parse_time_hhmm(value: str) -> dtime:
    hour_str, minute_str = value.split(":")
    hour, minute = int(hour_str), int(minute_str)

    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError("Invalid time")

    return dtime(hour=hour, minute=minute, tzinfo=ZoneInfo(TIMEZONE))


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    await update.message.reply_text(
        "البوت شغال ✅\n"
        f"Chat ID: {chat.id}\n"
        f"الوقت المجدول: {SEND_TIME}\n"
        "استخدم /id للحصول على رقم هذا الشات."
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "/start - فحص البوت\n"
        "/id - عرض رقم الشات\n"
        "الإرسال التلقائي مضبوط من متغيرات Railway."
    )


async def id_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(f"Chat ID: {update.effective_chat.id}")


async def send_daily(context: ContextTypes.DEFAULT_TYPE) -> None:
    try:
        await context.bot.send_message(
            chat_id=TARGET_CHAT_ID,
            text=MESSAGE_TEXT,
        )
        logging.info("Scheduled message sent to %s", TARGET_CHAT_ID)
    except Exception as exc:
        logging.exception("Failed to send scheduled message: %s", exc)


def main() -> None:
    require_env()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("id", id_cmd))

    app.job_queue.run_daily(
        send_daily,
        time=parse_time_hhmm(SEND_TIME),
        name="daily_message",
    )

    print("Bot started.")
    app.run_polling()


if __name__ == "__main__":
    main()
