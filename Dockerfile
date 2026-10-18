# Multi-stage Dockerfile — две стадии: сборка зависимостей и финальный runtime-образ

# --- Стадия 1: builder — установка Python-пакетов в отдельный prefix ---
FROM python:3.12-slim AS builder

# Рабочая директория внутри контейнера сборки
WORKDIR /build

# Копируем только список зависимостей (слой кэшируется при неизменном requirements.txt)
COPY requirements.txt .

# Устанавливаем зависимости в /install без лишних файлов pip cache
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# --- Стадия 2: runtime — минимальный образ только с приложением ---
FROM python:3.12-slim

# Метаданные образа (необязательно, но полезно для документации)
LABEL maintainer="exam-docker-ticket-3"
LABEL description="FastAPI todo app with projects"

# Рабочая директория приложения
WORKDIR /app

# Копируем установленные пакеты из стадии builder
COPY --from=builder /install /usr/local

# Копируем исходный код приложения
COPY app ./app

# Переменная окружения: Python не пишет .pyc в диск и не буферизует stdout (логи в docker logs)
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Порт, на котором слушает uvicorn
EXPOSE 8000

# Команда запуска ASGI-сервера (0.0.0.0 — доступ из других контейнеров и с хоста)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
