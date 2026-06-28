# -*- coding: utf-8 -*-
import logging
import os

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler

from handlers.download_handlers import handle_link, button_callback
from keyboards.inline_keyboards import start_keyboard

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("BOT_TOKEN")


async def start(update: Update, context):
    user = update.effective_user
    await update.message.reply_text(
        f"🎯 **به ربات دانلود‌کننده‌ی مطلق خوش آمدید، {user.first_name}!**\n\n"
        "🌐 من می‌توانم هر فایلی را از هر لینکی دانلود کنم.\n"
        "📥 فقط کافیست لینک مورد نظر را برای من ارسال کنید.\n\n"
        "✨ **ویژگی‌های من:**\n"
        "• دانلود از تمام سایت‌ها (حتی شبکه‌های خصوصی)\n"
        "• پشتیبانی از یوتیوب، اینستاگرام و ۱۵۰۰+ سایت دیگر با yt-dlp\n"
        "• دکمه‌های مدرن و تعاملی\n"
        "• سرعت بالا\n\n"
        "از دکمه‌های زیر برای اطلاعات بیشتر استفاده کنید:",
        reply_markup=start_keyboard(),
        parse_mode="Markdown",
    )


def main():
    # افزایش زمان‌های timeout برای جلوگیری از قطعی زودهنگام
    app = (
        Application.builder()
        .token(TOKEN)
        .connect_timeout(60.0)   # حداکثر ۶۰ ثانیه برای برقراری اتصال
        .read_timeout(60.0)      # حداکثر ۶۰ ثانیه برای دریافت پاسخ
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))
    app.add_handler(CallbackQueryHandler(button_callback))

    app.run_polling()


if __name__ == "__main__":
    main()
