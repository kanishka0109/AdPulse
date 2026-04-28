# AdPulse application image (ETL + ML training + chatbot API).
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential default-libmysqlclient-dev pkg-config curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY . .

RUN useradd -ms /bin/bash adpulse && chown -R adpulse:adpulse /app
USER adpulse

EXPOSE 8000

CMD ["uvicorn", "chatbot.api.server:app", "--host", "0.0.0.0", "--port", "8000"]
