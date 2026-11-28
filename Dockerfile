# 1. اختار نسخة بايثون
FROM python:3.11-slim

# 2. اضبط الوقت على اليمن
ENV TZ=Asia/Aden

# 3. مجلد الشغل
WORKDIR /app

# 4. انسخ ملف المكتبات ونزلها
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. نزل الادوات اللي يحتاجها البوت
# ffmpeg = حق قص وتقسيم الفيديو 45 ميجا
# git = حق تحديث الكود
RUN apt-get update && apt-get install -y ffmpeg git && rm -rf /var/lib/apt/lists/*

# 6. انسخ كل ملفات البوت
COPY . .

# 7. خلي البوت يشتغل تلقائي
CMD ["python", "bot.py"]
