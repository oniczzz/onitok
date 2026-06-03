import os
import re
import asyncio
import yt_dlp
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

BOT_TOKEN = "8937476078:AAGHiJkXoApD4sOxg4DBOpiDvSq0Uj_6PyU"

def is_tiktok_url(text):
    pattern = r'(https?://)?(www\.)?(tiktok\.com|vm\.tiktok\.com|vt\.tiktok\.com)/.+'
    return bool(re.search(pattern, text))

def sync_download(url):
    os.makedirs("downloads", exist_ok=True)
    ydl_opts = {
        "outtmpl": "downloads/%(id)s.%(ext)s",
        "format": "mp4",
        "quiet": True,
        "extractor_args": {"tiktok": {"api_hostname": "api22-normal-c-useast2a.tiktokv.com"}},
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text or ""

    if not is_tiktok_url(text):
        await update.message.reply_text("Скинь ссылку на TikTok 👀")
        return

    msg = await update.message.reply_text("⏳ Скачиваю...")

    try:
        loop = asyncio.get_event_loop()
        filepath = await loop.run_in_executor(None, lambda: sync_download(text))

        with open(filepath, "rb") as video:
            await update.message.reply_video(video=video, caption="Готово ✅")

        os.remove(filepath)
        await msg.delete()

    except Exception as e:
        await msg.edit_text(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Бот запущен ✅")
    app.run_polling()
