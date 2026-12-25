import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))

videos = {}
files = {}
counter = {"v": 0, "f": 0}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # লিংক দিয়ে আসলে: /start v1
    if context.args:
        code = context.args[0]
        if code.startswith("v") and code[1:] in videos:
            await update.message.reply_video(video=videos[code[1:]])
            return
        if code.startswith("f") and code[1:] in files:
            await update.message.reply_document(document=files[code[1:]])
            return
        await update.message.reply_text("এই কোডের ভিডিও/ফাইল পাওয়া যায় নাই।")
        return

    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("ভিডিও পাইতে তোমাকে যে কোড দেওয়া হইছে, ঐটা পাঠাও। যেমন: /v1")
        return
    await update.message.reply_text(f"Bot চালু ✅\nভিডিও আছে: {len(videos)} টা\nফাইল আছে: {len(files)} টা\n\nভিডিও পাঠাইলে বট আলাদা কোড দিবে।\nসব কোড দেখতে /list লিখো।")

async def list_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    msg = "📋 তোমার সব ভিডিও:\n"
    bot_user = context.bot.username
    for k in videos:
        msg += f"/v{k} - লিংক: https://t.me/{bot_user}?start=v{k}\n"
    msg += "\n📋 সব ফাইল:\n"
    for k in files:
        msg += f"/f{k} - লিংক: https://t.me/{bot_user}?start=f{k}\n"
    if not videos and not files:
        msg = "এখনো কিছু দেওয়া হয় নাই।"
    await update.message.reply_text(msg)

async def get_one(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()  # /v1 বা /f2
    code = text[1:]
    if code.startswith("v"):
        key = code[1:]
        if key in videos:
            await update.message.reply_video(video=videos[key])
        else:
            await update.message.reply_text("এই কোডের ভিডিও নাই।")
    elif code.startswith("f"):
        key = code[1:]
        if key in files:
            await update.message.reply_document(document=files[key])
        else:
            await update.message.reply_text("এই কোডের ফাইল নাই।")

async def save_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("তুমি Admin না।")
        return
    bot_user = context.bot.username
    if update.message.video:
        counter["v"] += 1
        k = str(counter["v"])
        videos[k] = update.message.video.file_id
        await update.message.reply_text(f"ভিডিও সেভ হইছে ✅\n\nএই ভিডিওর কোড: /v{k}\nলিংক: https://t.me/{bot_user}?start=v{k}\n\nএই লিংকটা যারে দিবা, সে এই ভিডিওটাই পাইবো।")
    elif update.message.document:
        counter["f"] += 1
        k = str(counter["f"])
        files[k] = update.message.document.file_id
        await update.message.reply_text(f"ফাইল সেভ হইছে ✅\n\nএই ফাইলের কোড: /f{k}\nলিংক: https://t.me/{bot_user}?start=f{k}")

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
    app.add_handler(CommandHandler("list", list_cmd))
    app.add_handler(MessageHandler(filters.Regex(r"^/[vf]\d+$"), get_one))
    app.add_handler(MessageHandler(filters.VIDEO | filters.Document.ALL, save_media))
    print("Bot Running...")
    app.run_polling()
