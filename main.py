import os
import threading
import random
import string
from http.server import HTTPServer, BaseHTTPRequestHandler
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))
BOT_USERNAME = "EasyFileDeliveryBot"

videos = {}
files = {}

def new_code():
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=6))

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # মেম্বার লিংকে চাপ দিলে অটো ভিডিও আসবে
    if context.args:
        code = context.args[0]
        if code.startswith("v-") and code[2:] in videos:
            await update.message.reply_video(video=videos[code[2:]])
            return
        if code.startswith("f-") and code[2:] in files:
            await update.message.reply_document(document=files[code[2:]])
            return
        await update.message.reply_text("এই লিংকের ভিডিও পাওয়া যায় নাই।")
        return
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("গ্রুপ থেকে লিংকে চাপ দিয়ে আসো, ভিডিও পেয়ে যাবা।")
        return
    await update.message.reply_text(f"Bot চালু ✅\nভিডিও আছে: {len(videos)} টা\n\nভিডিও পাঠাও, আমি গ্রুপের জন্য রেডি লিংক বানাইয়া দিমু।")

async def list_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    msg = "📋 সব ভিডিওর লিংক:\n"
    for k in videos:
        msg += f"https://t.me/{BOT_USERNAME}?start=v-{k}\n"
    if not videos:
        msg = "এখনো ভিডিও নাই।"
    await update.message.reply_text(msg)

async def save_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("তুমি Admin না।")
        return
    # ভিডিওর সাথে তুমি যে লেখা দিবা, ঐটাই গ্রুপ পোস্টের নাম হবে। যেমন: Setup Video
    title = update.message.caption if update.message.caption else "Video"
    if update.message.video:
        code = new_code()
        while code in videos:
            code = new_code()
        videos[code] = update.message.video.file_id
        link = f"https://t.me/{BOT_USERNAME}?start=v-{code}"
        await update.message.reply_text(
            f"ভিডিও সেভ হইছে ✅\n\n"
            f"👇 এইটা কপি করে গ্রুপে পোস্ট করো:\n\n"
            f"{title} 👇\n{link}\n\n"
            f"মেম্বার লিংকে চাপ দিলেই এই ভিডিওটাই পাবে।"
        )
    elif update.message.document:
        code = new_code()
        while code in files:
            code = new_code()
        files[code] = update.message.document.file_id
        link = f"https://t.me/{BOT_USERNAME}?start=f-{code}"
        await update.message.reply_text(f"ফাইল সেভ হইছে ✅\n\n👇 গ্রুপে পোস্ট করো:\n\n{title} 👇\n{link}")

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
    app.add_handler(MessageHandler(filters.VIDEO | filters.Document.ALL, save_media))
    print("Bot Running...")
    app.run_polling()
