FROM python:3.11-slim
RUN apt-get update && apt-get install -y ffmpeg curl && rm -rf /var/lib/apt/lists/*
RUN curl -L https://github.com/tdlib/telegram-bot-api/releases/download/v8.2/telegram-bot-api -o /usr/local/bin/telegram-bot-api && chmod +x /usr/local/bin/telegram-bot-api
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY bot.py .
CMD sh -c "telegram-bot-api --api-id=${API_ID} --api-hash=${API_HASH} --local --http-port=8081 > /tmp/api.log 2>&1 & echo $! > /tmp/api.pid; for i in 1 2 3 4 5 6 7 8 9 10; do sleep 2; if curl -s http://localhost:8081 > /dev/null; then echo 'API READY'; break; fi; echo waiting-api-$i; cat /tmp/api.log; done; cat /tmp/api.log; python bot.py"
