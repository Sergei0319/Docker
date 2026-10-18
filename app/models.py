# Файл app/models.py
# ORM-модели SQLAlchemy: таблицы projects и tasks со связью один-ко-многим (FK project_id).

# Boolean — тип поля done (выполнена ли задача)
from sqlalchemy import Boolean

# Column, ForeignKey, Integer, String — описание столбцов таблиц
from sqlalchemy import Column, ForeignKey, Integer, String

# relationship — навигация project.tasks и task.project в Python-коде
from sqlalchemy.orm import relationship

# Base — общий declarative base из database.py
from app.database import Base


class Project(Base):
    """
    Модель таблицы projects.
    Поля по заданию: id, name, owner.
    """

    # Имя таблицы в PostgreSQL
    __tablename__ = "projects"

    # Первичный ключ, автоинкремент
    id = Column(Integer, primary_key=True, index=True)

    # Название проекта
    name = Column(String(255), nullable=False)

    # Владелец проекта (строка, без отдельной таблицы пользователей)
    owner = Column(String(255), nullable=False)

    # Связь: один проект — много задач; cascade delete-orphan удаляет задачи при удалении проекта
    tasks = relationship("Task", back_populates="project", cascade="all, delete-orphan")


class Task(Base):
    """
    Модель таблицы tasks.
    Поля: id, title, done, project_id → projects.id.
    """

    # Имя таблицы в PostgreSQL
    __tablename__ = "tasks"

    # Первичный ключ
    id = Column(Integer, primary_key=True, index=True)

    # Заголовок задачи
    title = Column(String(500), nullable=False)

    # Флаг выполнения (по умолчанию False — не выполнена)
    done = Column(Boolean, default=False, nullable=False)

    # Внешний ключ на projects.id (требование билета: связь таблиц)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)

    # Обратная связь к проекту
    project = relationship("Project", back_populates="tasks")
