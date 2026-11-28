import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")

# ===== بيانات تجريبية - بعدين بنربطها بقاعدة بيانات =====
SERIES_DATA = {
    "arabic_2024": ["عثمان 2024", "الحشاشين", "العتاولة"],
    "arabic_2023": ["جعفر العمدة", "الكبير اوي 7"],
    "turkish_2024": ["المؤسس عثمان", "الخائن"],
    "foreign_2024": ["The Last Of Us", "House Of Dragon"],
}
ANIME_LIST = ["ناروتو", "ون بيس", "هجوم العمالقة", "دراغون بول", "ديث نوت", "قاتل الشياطين"]

def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎬 مسلسلات", callback_data="series")],
        [InlineKeyboardButton("🎌 انمي", callback_data="anime")],
        [InlineKeyboardButton("🎥 افلام", callback_data="movies")],
        [InlineKeyboardButton("🤖 ذكاء اصطناعي - ابحث باي شي", callback_data="ai_search")],
        [InlineKeyboardButton("📥 يوتيوب | تيك توك | انستا", callback_data="download")],
        [InlineKeyboardButton("🖼️ صورة -> فيديو AI", callback_data="img_to_video")],
        [InlineKeyboardButton("✍️ نص -> فيديو AI", callback_data="text_to_video")],
        [InlineKeyboardButton("✂️ قص فيديو 45 ميجا", callback_data="split")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("اهلا فيك في بوت الفارس 🤠\nاختر:", reply_markup=main_menu())

async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    # ===== 1. مسلسلات -> انواع =====
    if data == "series":
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🇸🇦 مسلسل عربي", callback_data="series_arabic")],
            [InlineKeyboardButton("🇹🇷 مسلسل تركي", callback_data="series_turkish")],
            [InlineKeyboardButton("🇺🇸 مسلسل اجنبي", callback_data="series_foreign")],
            [InlineKeyboardButton("🔙 رجوع", callback_data="back")],
        ])
        await query.message.reply_text("اختر نوع المسلسل:", reply_markup=kb)

    # ===== 2. اختر السنة =====
    elif data in ["series_arabic", "series_turkish", "series_foreign"]:
        context.user_data["series_type"] = data
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("2024", callback_data=f"year_2024"),
             InlineKeyboardButton("2023", callback_data=f"year_2023")],
            [InlineKeyboardButton("2022", callback_data=f"year_2022"),
             InlineKeyboardButton("2021", callback_data=f"year_2021")],
            [InlineKeyboardButton("🔙 رجوع", callback_data="back")],
        ])
        await query.message.reply_text("اختر العام:", reply_markup=kb)

    # ===== 3. اعرض مسلسلات هذاك العام =====
    elif data.startswith("year_"):
        year = data.split("_")[1]
        stype = context.user_data.get("series_type", "series_arabic") # arabic / turkish / foreign
        key = f"{stype.split('_')[1]}_{year}" # arabic_2024
        lst = SERIES_DATA.get(key, ["ما فيه مسلسلات في هالسنة - جاري الاضافة"])
        text = f"مسلسلات {year}:\n\n" + "\n".join([f"🎬 {x}" for x in lst]) + "\n\nاكتب اسم المسلسل عشان انزله لك في التليجرام 👇"
        context.user_data["mode"] = "series_download"
        await query.message.reply_text(text)

    # ===== 4. انمي - كل الانميات =====
    elif data == "anime":
        text = "🎌 كل الانميات:\n\n" + "\n".join([f"▶️ {x}" for x in ANIME_LIST]) + "\n\nاكتب اسم الانمي - وبنزله لك فيديو في التليجرام - مش يوتيوب ✅"
        context.user_data["mode"] = "anime_download"
        await query.message.reply_text(text)

    # ===== 5. افلام - بحث AI =====
    elif data == "movies":
        context.user_data["mode"] = "movies"
        await query.message.reply_text("🎥 اكتب اي شي - والذكاء الاصطناعي بيطلعه لك:\nمثال: فيلم اكشن - فيلم رعب 2024 - فيلم مصري قديم")

    # ===== 6. زر الذكاء الاصطناعي العام =====
    elif data == "ai_search":
        context.user_data["mode"] = "ai_search"
        await query.message.reply_text("🤖 زر الذكاء الاصطناعي\nاكتب اي شي تريده - مسلسل - فيلم - انمي - اغنية - وانا بجيبه لك:\nمثال: ابغى مسلسل تركي رومانسي")

    elif data == "download":
        context.user_data["mode"] = "download"
        await query.message.reply_text("ارسل رابط يوتيوب / تيك توك / انستا - وبنزله لك في التليجرام")
    elif data == "img_to_video":
        context.user_data["mode"] = "img_to_video"
        await query.message.reply_text("ارسل صورة - بحولها فيديو AI 🤖")
    elif data == "text_to_video":
        context.user_data["mode"] = "text_to_video"
        await query.message.reply_text("ارسل نص - بحوله فيديو AI 🤖")
    elif data == "split":
        context.user_data["mode"] = "split"
        await query.message.reply_text("ارسل الفيديو - بقصه لك 45 ميجا ✂️")
    elif data == "back":
        await query.message.reply_text("القائمة الرئيسية:", reply_markup=main_menu())

async def handle_msg(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mode = context.user_data.get("mode", "")
    text = update.message.text or ""
    # هنا البحث الذكي - لو كتب اي شي
    if mode in ["series_download", "anime_download", "movies", "ai_search"]:
        await update.message.reply_text(f"🔍 جاري البحث عن: {text}\nبنزله لك في التليجرام... ⏳\n(هنا بنربط البحث الحقيقي بعدين)")
    else:
        await update.message.reply_text(f"وصلني: {text} - الوضع: {mode}")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_click))
    app.add_handler(MessageHandler(filters.ALL, handle_msg))
    print("البوت شغال...")
    app.run_polling()

if __name__ == "__main__":
    main()
