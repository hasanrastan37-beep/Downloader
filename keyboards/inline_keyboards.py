# -*- coding: utf-8 -*-
from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def start_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("📖 راهنما", callback_data="help"),
            InlineKeyboardButton("🌐 پروکسی", callback_data="proxy"),
        ],
        [
            InlineKeyboardButton("📊 وضعیت", callback_data="status"),
            InlineKeyboardButton("⚙️ تنظیمات", callback_data="settings"),
        ],
        [
            InlineKeyboardButton("📥 دانلود همزمان", callback_data="batch_download"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def download_options_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("🎥 ویدئو با کیفیت بالا", callback_data="quality_high"),
            InlineKeyboardButton("🎬 ویدئو با کیفیت پایین", callback_data="quality_low"),
        ],
        [
            InlineKeyboardButton("🎵 فقط صدا (MP3)", callback_data="audio_only"),
            InlineKeyboardButton("📁 دانلود مستقیم", callback_data="direct_download"),
        ],
        [
            InlineKeyboardButton("❌ لغو", callback_data="cancel_download"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def progress_keyboard(percentage):
    filled = int(percentage / 10)
    bar = "█" * filled + "░" * (10 - filled)
    keyboard = [
        [
            InlineKeyboardButton(f"{bar} {percentage}%", callback_data="dummy"),
        ],
        [
            InlineKeyboardButton("❌ لغو دانلود", callback_data="cancel_download"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


def settings_keyboard():
    keyboard = [
        [
            InlineKeyboardButton("🔊 صدا", callback_data="settings_audio"),
            InlineKeyboardButton("🎞️ کیفیت", callback_data="settings_quality"),
        ],
        [
            InlineKeyboardButton("📁 مسیر ذخیره‌سازی", callback_data="settings_path"),
            InlineKeyboardButton("🌐 پروکسی", callback_data="settings_proxy"),
        ],
        [
            InlineKeyboardButton("🔙 بازگشت", callback_data="back_to_main"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)
