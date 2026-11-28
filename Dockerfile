FROM python:3.11-slim
RUN apt-get update && apt-get install -y ffmpeg git cmake g++ zlib1g-dev libssl-dev && rm -rf /var/lib/apt/lists/*
RUN git clone --recursive https://github.com/tdlib/telegram-bot-api.git /telegram-bot-api
RUN cd /telegram-bot-api && mkdir build && cd build && cmake .. && cmake --build . -- -j4
RUN cp /telegram-bot-api/build/telegram-bot-api /usr/local/bin/
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY bot.py .
CMD telegram-bot-api --api-id=${API_ID} --api-hash=${API_HASH} --local --http-port=8081 > /tmp/api.log 2>&1 & sleep 5 && python bot.py
