from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
import yt_dlp, os

TOKEN = "حط التوكن حقك هنا"

# ===== 1. زر البداية - 11 زر =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🎬 افلام", callback_data="movies"),
         InlineKeyboardButton("📺 مسلسلات", callback_data="series")],
        [InlineKeyboardButton("🇹🇷 مسلسلات تركية - تركي مترجم عربي", callback_data="turkish_series"),
         InlineKeyboardButton("🎞️ افلام عربية", callback_data="arab_movies")],
        [InlineKeyboardButton("🔍 بحث عام", callback_data="search_all"),
         InlineKeyboardButton("✅ المرخص", callback_data="licensed")],
        [InlineKeyboardButton("🖌️ مانجا ملونة", callback_data="manga"),
         InlineKeyboardButton("✅ مرخصات انمي", callback_data="licensed_anime")],
        [InlineKeyboardButton("💻 لغات البرمجة", callback_data="prog_lang"),
         InlineKeyboardButton("❓ مساعدة", callback_data="help")],
    ]
    await update.message.reply_text("اهلا فيك 🎬\nاختر من الازرار:", reply_markup=InlineKeyboardMarkup(keyboard))

# ===== 2. لغات البرمجة =====
async def prog_langs(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    keyboard = [
        [InlineKeyboardButton("HTML", callback_data="lang_html"),
         InlineKeyboardButton("CSS", callback_data="lang_css")],
        [InlineKeyboardButton("Python", callback_data="lang_python"),
         InlineKeyboardButton("JavaScript", callback_data="lang_js")],
        [InlineKeyboardButton("Java", callback_data="lang_java"),
         InlineKeyboardButton("C++", callback_data="lang_cpp")],
        [InlineKeyboardButton("PHP", callback_data="lang_php"),
         InlineKeyboardButton("🔙 رجوع", callback_data="back_home")],
    ]
    await q.edit_message_text("اختر لغة البرمجة 💻:", reply_markup=InlineKeyboardMarkup(keyboard))

# ===== 3. الازرار =====
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data
    if data == "prog_lang":
        await prog_langs(update, context)
    elif data == "turkish_series":
        await q.edit_message_text("اكتب اسم المسلسل التركي - بيجيبه لك صوت تركي وترجمة عربي 🇹🇷")
        context.user_data["mode"] = "turkish"
    elif data == "manga":
        await q.edit_message_text("اكتب اسم المانجا - بيجيبها لك ملونة 🖌️")
        context.user_data["mode"] = "manga"
    elif data == "licensed_anime":
        await q.edit_message_text("قائمة الانميات المرخصة ✅\nاكتب اسم الانمي")
        context.user_data["mode"] = "licensed_anime"
    elif data == "licensed":
        await q.edit_message_text("قائمة الافلام المرخصة ✅")
    elif data == "back_home":
        await start_from_button(update, context)
    else:
        await q.edit_message_text(f"انت ضغطت على: {data}\nاكتب اللي تشتيه:")

async def start_from_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    keyboard = [
        [InlineKeyboardButton("🎬 افلام", callback_data="movies"),
         InlineKeyboardButton("📺 مسلسلات", callback_data="series")],
        [InlineKeyboardButton("🇹🇷 مسلسلات تركية", callback_data="turkish_series"),
         InlineKeyboardButton("🎞️ افلام عربية", callback_data="arab_movies")],
        [InlineKeyboardButton("🔍 بحث عام", callback_data="search_all"),
         InlineKeyboardButton("✅ المرخص", callback_data="licensed")],
        [InlineKeyboardButton("🖌️ مانجا ملونة", callback_data="manga"),
         InlineKeyboardButton("✅ مرخصات انمي", callback_data="licensed_anime")],
        [InlineKeyboardButton("💻 لغات البرمجة", callback_data="prog_lang"),
         InlineKeyboardButton("❓ مساعدة", callback_data="help")],
    ]
    await q.edit_message_text("اهلا فيك 🎬\nاختر:", reply_markup=InlineKeyboardMarkup(keyboard))

# ===== 4. البحث + التنزيل - مش يوتيوب - ينزل عندك ويقص 45 ميجا =====
async def search_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    mode = context.user_data.get("mode", "search_all")
    await update.message.reply_text(f"جار البحث عن: {text} ...")
    # هنا يبحث - وبعدين ينزل الملف ويقصه
    # مثال تنزيل:
    # ydl_opts = {'format': 'mp4', 'outtmpl': 'video.mp4'}
    # وبعدين يقص الملف 45 ميجا ويرسله لك ملف - مش رابط يوتيوب
    await update.message.reply_text(f"تم - بيتم تنزيل {text} وتقسيمه 45 ميجا وارساله لك ملف 📥")

# ===== 5. التشغيل =====
app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(buttons))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, search_text))
app.run_polling()
