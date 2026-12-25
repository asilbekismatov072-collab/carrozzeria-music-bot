import os
import subprocess
import tempfile
from pathlib import Path
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.environ["BOT_TOKEN"]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🚘 CARROZERIA MUSIC ga xush kelibsiz!\n"
        "🎵 Menga MP3 musiqa yuboring."
    )

async def music(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    audio = msg.audio or msg.document

    if not audio or not audio.file_name.lower().endswith(".mp3"):
        await msg.reply_text("Iltimos, MP3 fayl yuboring.")
        return

    await msg.reply_text("🎧 Musiqa qayta ishlanmoqda...")

    with tempfile.TemporaryDirectory() as folder:
        source = Path(folder) / "input.mp3"
        result = Path(folder) / "carrozzeria.mp3"

        file = await context.bot.get_file(audio.file_id)
        await file.download_to_drive(source)

        process = subprocess.run([
            "ffmpeg", "-y", "-i", str(source),
            "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-codec:a", "libmp3lame", "-b:a", "320k",
            str(result)
        ], capture_output=True)

        if process.returncode != 0:
            await msg.reply_text("Audio qayta ishlanmadi. Keyinroq urinib ko‘ring.")
            return

        with open(result, "rb") as f:
            await msg.reply_audio(f, filename="Carrozzeria.mp3")

async def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.AUDIO | filters.Document.ALL, music))
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await asyncio.Event().wait()

import asyncio

if __name__ == "__main__":
    asyncio.run(main())
