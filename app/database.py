# Файл app/database.py
# Настройка подключения к PostgreSQL через SQLAlchemy: engine, фабрика сессий, Base для моделей.

# Импорт os — чтение переменной окружения DATABASE_URL
import os

# Импорт create_engine — создаёт объект подключения к БД
from sqlalchemy import create_engine

# sessionmaker — фабрика сессий для работы с БД в рамках запроса
from sqlalchemy.orm import sessionmaker

# declarative_base — базовый класс для ORM-моделей (таблицы projects и tasks)
from sqlalchemy.orm import declarative_base

# URL подключения: из окружения или значение по умолчанию для локальной разработки
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://todo_user:todo_pass@localhost:5432/todo_db",
)

# Engine — пул соединений с PostgreSQL
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# SessionLocal — класс сессии; autocommit=False — явный commit; autoflush=False — контроль flush вручную
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base — все модели наследуют от него; metadata используется для create_all
Base = declarative_base()


def get_db():
    """
    Зависимость FastAPI: открывает сессию БД на время запроса и закрывает после ответа.
    yield передаёт сессию в обработчик; finally гарантирует закрытие даже при ошибке.
    """
    # Создаём новую сессию для текущего HTTP-запроса
    db = SessionLocal()
    try:
        # Отдаём сессию в endpoint (Depends(get_db))
        yield db
    finally:
        # Закрываем сессию и возвращаем соединение в пул
        db.close()
