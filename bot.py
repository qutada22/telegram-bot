import os, logging, tempfile, yt_dlp
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = "8602666013:AAHIv4oIOWf983xndwC9KDxCBuLXr4mkPWk"
logging.basicConfig(level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 أرسل لي رابط فيديو أو صورة وسأحمله لك!")

async def download_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    if not url.startswith("http"):
        await update.message.reply_text("⚠️ أرسل رابطاً صحيحاً")
        return
    wait_msg = await update.message.reply_text("⏳ جاري التحميل...")
    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            with yt_dlp.YoutubeDL({"outtmpl": os.path.join(tmpdir, "%(title)s.%(ext)s"), "format": "best[filesize<50M]/best", "noplaylist": True, "quiet": True}) as ydl:
                info = ydl.extract_info(url, download=True)
                title = info.get("title", "media")
                files = os.listdir(tmpdir)
                if not files:
                    await wait_msg.edit_text("❌ فشل التحميل.")
                    return
                f_path = os.path.join(tmpdir, files[0])
                ext = files[0].split(".")[-1].lower()
                await wait_msg.edit_text("📤 جاري الإرسال...")
                with open(f_path, "rb") as f:
                    if ext in ["mp4","mkv","webm","avi"]:
                        await update.message.reply_video(video=f, caption=f"🎬 {title}")
                    elif ext in ["jpg","jpeg","png","webp"]:
                        await update.message.reply_photo(photo=f, caption=f"🖼 {title}")
                    else:
                        await update.message.reply_document(document=f, caption=f"📁 {title}")
                await wait_msg.delete()
    except Exception as e:
        await wait_msg.edit_text(f"❌ خطأ: {str(e)[:200]}")

app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_media))
print("✅ البوت يعمل!")
app.run_polling()
