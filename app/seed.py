# Файл app/seed.py
# Наполнение БД демонстрационными проектами и задачами при первом запуске (если таблицы пустые).

# Session — тип сессии SQLAlchemy для аннотаций
from sqlalchemy.orm import Session

# Импорт моделей для создания записей
from app.models import Project, Task


def seed_database(db: Session) -> None:
    """
    Добавляет тестовые данные, если в таблице projects ещё нет строк.
    Вызывается из main.py после create_all.
    """
    # Проверяем, есть ли уже хотя бы один проект
    existing = db.query(Project).first()
    if existing is not None:
        # Данные уже есть — не дублируем сид при каждом рестарте
        return

    # Создаём первый демо-проект
    project_a = Project(name="Учёба", owner="Сергей")
    # Создаём второй демо-проект
    project_b = Project(name="Дом", owner="Сергей")

    # Добавляем проекты в сессию (пока без commit — нужны id для FK задач после flush)
    db.add(project_a)
    db.add(project_b)
    # flush отправляет INSERT в БД и заполняет project_a.id, project_b.id
    db.flush()

    # Задачи для проекта «Учёба»
    db.add(Task(title="Сдать экзамен Docker", done=False, project_id=project_a.id))
    db.add(Task(title="Прочитать README", done=True, project_id=project_a.id))

    # Задачи для проекта «Дом»
    db.add(Task(title="Купить продукты", done=False, project_id=project_b.id))

    # Фиксируем все изменения в PostgreSQL
    db.commit()
