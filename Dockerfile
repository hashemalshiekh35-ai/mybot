FROM python:3.11-slim
RUN apt-get update && apt-get install -y ffmpeg curl && rm -rf /var/lib/apt/lists/*
RUN curl -L https://github.com/tdlib/telegram-bot-api/releases/download/v8.2/telegram-bot-api -o /usr/local/bin/telegram-bot-api && chmod +x /usr/local/bin/telegram-bot-api
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY bot.py .
CMD telegram-bot-api --api-id=${API_ID} --api-hash=${API_HASH} --local --http-port=8081 > /tmp/api.log 2>&1 & sleep 5 && python bot.py
