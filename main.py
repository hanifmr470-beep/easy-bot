import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))

saved = {"videos": [], "files": []}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("তুমি Admin না")
        return
    await update.message.reply_text(f"Bot চালু হইছে ✅\nভিডিও আছে: {len(saved['videos'])} টা\nফাইল আছে: {len(saved['files'])} টা\n\nভিডিও দিতে ভিডিও পাঠাও।\nসব ভিডিও পাইতে /video লিখো।\nসব ফাইল পাইতে /file লিখো।")

async def video_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not saved["videos"]:
        await update.message.reply_text("এখনো কোনো ভিডিও দেওয়া হয় নাই।")
        return
    await update.message.reply_text(f"মোট {len(saved['videos'])} টা ভিডিও পাঠাইতেছি...")
    for vid in saved["videos"]:
        await update.message.reply_video(video=vid)

async def file_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not saved["files"]:
        await update.message.reply_text("এখনো কোনো ফাইল দেওয়া হয় নাই।")
        return
    await update.message.reply_text(f"মোট {len(saved['files'])} টা ফাইল পাঠাইতেছি...")
    for f in saved["files"]:
        await update.message.reply_document(document=f)

async def save_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("তুমি Admin না, তাই সেভ হবে না।")
        return
    if update.message.video:
        saved["videos"].append(update.message.video.file_id)
        await update.message.reply_text(f"ভিডিও সেভ হইছে ✅ এখন মোট ভিডিও: {len(saved['videos'])} টা")
    elif update.message.document:
        saved["files"].append(update.message.document.file_id)
        await update.message.reply_text(f"ফাইল সেভ হইছে ✅ এখন মোট ফাইল: {len(saved['files'])} টা")

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is Running")
    def log_message(self, *args):
        pass

def run_web():
    port = int(os.environ.get("PORT", "10000"))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

if __name__ == "__main__":
    threading.Thread(target=run_web, daemon=True).start()
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("video", video_cmd))
    app.add_handler(CommandHandler("file", file_cmd))
    app.add_handler(MessageHandler(filters.VIDEO | filters.Document.ALL, save_media))
    print("Bot Running...")
    app.run_polling()
