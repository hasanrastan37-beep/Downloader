# -*- coding: utf-8 -*-
import os
import tempfile

from telegram import Update
from telegram.ext import ContextTypes

from utils.downloader import download_file, download_with_ytdlp
from keyboards.inline_keyboards import (
    download_options_keyboard,
    progress_keyboard,
    start_keyboard,
    settings_keyboard,
)

MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 50_000_000))


async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    user = update.effective_user

    if not (url.startswith(("http://", "https://", "ftp://"))):
        await update.message.reply_text("❌ لطفاً یک لینک معتبر وارد کنید.")
        return

    context.user_data["download_url"] = url

    await update.message.reply_text(
        f"✅ لینک دریافت شد، {user.first_name}!\n"
        "لطفاً نوع دانلود مورد نظر خود را انتخاب کنید:",
        reply_markup=download_options_keyboard(),
    )


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data
    url = context.user_data.get("download_url")

    if data == "help":
        await query.edit_message_text(
            "📖 **راهنمای کامل**\n\n"
            "۱. لینک مورد نظر را ارسال کنید.\n"
            "۲. نوع دانلود را انتخاب کنید.\n"
            "۳. منتظر بمانید تا فایل برای شما ارسال شود.\n\n"
            "🌐 **پشتیبانی از:**\n"
            "• تمام لینک‌های مستقیم (HTTP/HTTPS/FTP)\n"
            "• یوتیوب، اینستاگرام، تیک‌تاک و ۱۵۰۰+ سایت دیگر\n"
            "• شبکه‌های خصوصی (با تنظیم پروکسی)\n\n"
            "⚡ **نکته:** حداکثر حجم قابل ارسال ۵۰ مگابایت است.",
            parse_mode="Markdown",
            reply_markup=start_keyboard(),
        )

    elif data == "proxy":
        await query.edit_message_text(
            "🌐 **تنظیمات پروکسی**\n\n"
            "برای استفاده از پروکسی، متغیر `PROXY` را در فایل `.env` تنظیم کنید.\n"
            "پشتیبانی از پروتکل‌های HTTP، HTTPS و SOCKS.\n\n"
            "مثال: `http://user:pass@proxy:8080`",
            parse_mode="Markdown",
            reply_markup=start_keyboard(),
        )

    elif data == "status":
        await query.edit_message_text(
            "📊 **وضعیت ربات**\n\n"
            f"✅ وضعیت: **فعال**\n"
            f"📁 پوشه‌ی موقت: `{tempfile.gettempdir()}`\n"
            f"📦 حداکثر حجم: {MAX_FILE_SIZE//1024//1024} مگابایت\n"
            f"🌐 پروکسی: {'فعال' if os.getenv('PROXY') else 'غیرفعال'}\n",
            parse_mode="Markdown",
            reply_markup=start_keyboard(),
        )

    elif data == "settings":
        await query.edit_message_text(
            "⚙️ **تنظیمات پیشرفته**\n\n"
            "تنظیمات مربوط به دانلود را مدیریت کنید:",
            parse_mode="Markdown",
            reply_markup=settings_keyboard(),
        )

    elif data == "batch_download":
        await query.edit_message_text(
            "📥 **دانلود همزمان**\n\n"
            "لطفاً لیست لینک‌ها را (هر لینک در یک خط) ارسال کنید.",
            parse_mode="Markdown",
        )

    elif data in ["quality_high", "quality_low", "audio_only", "direct_download"]:
        if not url:
            await query.edit_message_text("❌ لینکی برای دانلود یافت نشد. لطفاً مجدداً لینک را ارسال کنید.")
            return

        status_msg = await query.edit_message_text(
            "⏳ در حال آماده‌سازی برای دانلود...",
            reply_markup=progress_keyboard(0),
        )

        try:
            if data == "direct_download" or not any(d in url for d in ["youtube.com", "youtu.be", "vimeo.com"]):
                file_path, size = await download_file(url)
            else:
                quality = "high" if data == "quality_high" else "low"
                file_path, size = await download_with_ytdlp(url, quality=quality, audio_only=(data == "audio_only"))

            if size > MAX_FILE_SIZE:
                await status_msg.edit_text(
                    f"⚠️ حجم فایل ({size//1024//1024} مگابایت) بیشتر از حد مجاز ({MAX_FILE_SIZE//1024//1024} مگابایت) است."
                )
                os.remove(file_path)
                return

            await status_msg.edit_text("📤 در حال ارسال فایل...")

            with open(file_path, "rb") as f:
                await update.effective_user.send_document(
                    document=f,
                    filename=os.path.basename(file_path),
                    caption=f"✅ **دانلود کامل شد!**\n"
                            f"📁 نام فایل: `{os.path.basename(file_path)}`\n"
                            f"📦 حجم: {size//1024} کیلوبایت",
                    parse_mode="Markdown",
                )

            await status_msg.delete()
            os.remove(file_path)

        except Exception as e:
            await status_msg.edit_text(f"❌ خطا در دانلود: `{str(e)}`", parse_mode="Markdown")

    elif data == "cancel_download":
        await query.edit_message_text("❌ عملیات دانلود لغو شد.")
        context.user_data.pop("download_url", None)

    elif data == "back_to_main":
        await query.edit_message_text(
            "به منوی اصلی بازگشتید:",
            reply_markup=start_keyboard(),
        )
