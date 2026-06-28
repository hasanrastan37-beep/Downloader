# -*- coding: utf-8 -*-
import os
import json
import tempfile
from urllib.parse import urlparse

import aiohttp
import yt_dlp

PROXY = os.getenv("PROXY")
TEMP_DIR = tempfile.gettempdir()
COOKIE_FILE = "cookies.json"

def load_cookies_for_domain(domain):
    """بارگذاری کوکی‌های یک دامنه خاص از فایل cookies.json"""
    if not os.path.exists(COOKIE_FILE):
        return {}
    with open(COOKIE_FILE, 'r') as f:
        all_cookies = json.load(f)
        # اگر دامنه با www شروع می‌شود، بدون www را هم چک کن
        for d in [domain, domain.replace('www.', '')]:
            if d in all_cookies:
                return all_cookies[d]
    return {}

async def download_file(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9,fa;q=0.8",
        "Connection": "keep-alive",
    }
    proxy = PROXY if PROXY else None
    domain = urlparse(url).netloc

    # بارگذاری کوکی از فایل
    cookies = load_cookies_for_domain(domain)
    cookie_jar = aiohttp.CookieJar()
    for name, value in cookies.items():
        cookie_jar.update_cookies({name: value})

    async with aiohttp.ClientSession(cookie_jar=cookie_jar) as session:
        async with session.get(url, headers=headers, proxy=proxy, allow_redirects=True, timeout=60) as resp:
            if resp.status == 403:
                raise Exception("❌ دسترسی ممنوع (403)! کوکی وارد شده معتبر نیست یا سایت نیاز به لاگین دارد.")
            if resp.status != 200:
                raise Exception(f"❌ خطا در دریافت: کد {resp.status}")

            # تشخیص نام فایل
            content_disposition = resp.headers.get('content-disposition')
            if content_disposition and 'filename=' in content_disposition:
                filename = content_disposition.split('filename=')[-1].strip('"')
            else:
                filename = url.split('/')[-1].split('?')[0] or "downloaded_file"

            temp_path = os.path.join(TEMP_DIR, filename)
            total_size = int(resp.headers.get('content-length', 0))

            with open(temp_path, 'wb') as f:
                async for chunk in resp.content.iter_chunked(1024 * 1024):
                    if chunk:
                        f.write(chunk)

            return temp_path, total_size

async def download_with_ytdlp(url, quality="high", audio_only=False):
    # ... (همان کد قبلی برای yt-dlp) ...
    if audio_only:
        format_spec = "bestaudio/best"
        postprocessors = [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}]
        ext = "mp3"
    else:
        format_spec = "bestvideo+bestaudio/best" if quality == "high" else "worstvideo+worstaudio/worst"
        postprocessors = []
        ext = "mp4"

    ydl_opts = {
        "format": format_spec,
        "outtmpl": os.path.join(TEMP_DIR, "%(title)s.%(ext)s"),
        "quiet": True,
        "no_warnings": True,
        "postprocessors": postprocessors,
        "proxy": PROXY,
        "ignoreerrors": True,
        "nooverwrites": True,
        "headers": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        }
    }

    def _sync_download():
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            if not info:
                raise Exception("محتوایی برای دانلود یافت نشد.")
            if audio_only:
                base_filename = ydl.prepare_filename(info).rsplit(".", 1)[0]
                file_path = f"{base_filename}.{ext}"
            else:
                file_path = ydl.prepare_filename(info)
            if not os.path.exists(file_path):
                for f in os.listdir(TEMP_DIR):
                    if info.get("title") in f:
                        file_path = os.path.join(TEMP_DIR, f)
                        break
            size = os.path.getsize(file_path) if os.path.exists(file_path) else 0
            return file_path, size

    import asyncio
    return await asyncio.to_thread(_sync_download)
