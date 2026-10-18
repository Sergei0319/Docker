# Файл app/main.py
# Точка входа FastAPI: создание app, таблиц БД, подключение роутеров и статики.

# Path — абсолютный путь к каталогу app (для StaticFiles)
from pathlib import Path

# FastAPI — основной класс приложения
from fastapi import FastAPI

# StaticFiles — раздача CSS из app/static
from fastapi.staticfiles import StaticFiles

# engine и SessionLocal — БД
from app.database import SessionLocal, engine

# Base и модели — create_all создаёт таблицы projects и tasks
from app.database import Base
from app import models  # noqa: F401 — импорт регистрирует модели на Base.metadata

# Роутеры страниц
from app.routes import projects, tasks

# Демо-данные при первом запуске
from app.seed import seed_database

# Экземпляр приложения с заголовком для документации OpenAPI (/docs)
app = FastAPI(title="Тудушник с проектами", version="1.0.0")

# Подключаем роутер проектов (/, /projects/{id})
app.include_router(projects.router)

# Подключаем роутер задач (/tasks, /tasks/new, /tasks/{id}, toggle-done)
app.include_router(tasks.router)

# Каталог static рядом с main.py
STATIC_DIR = Path(__file__).resolve().parent / "static"

# Монтируем /static → файлы CSS
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.on_event("startup")
def on_startup():
    """
    При старте контейнера/сервера: создать таблицы если их нет и заполнить seed.
    """
    # CREATE TABLE IF NOT EXISTS через metadata всех моделей
    Base.metadata.create_all(bind=engine)

    # Открываем сессию только для seed
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
