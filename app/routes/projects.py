# Файл app/routes/projects.py
# Страницы 1–2: список всех проектов и детальная страница одного проекта с его задачами.

# APIRouter — группа маршрутов с префиксом /projects
from fastapi import APIRouter

# Depends — внедрение сессии БД; HTTPException — 404 если проект не найден
from fastapi import Depends, HTTPException, Request

# Jinja2Templates — рендер HTML-шаблонов
from fastapi.templating import Jinja2Templates

# Session — тип ORM-сессии
from sqlalchemy.orm import Session

# get_db — зависимость для получения сессии PostgreSQL
from app.database import get_db

# Модели Project и Task
from app.models import Project, Task

# Создаём роутер без глобального prefix (корень / и /projects/{id} зарегистрируем явно)
router = APIRouter(tags=["projects"])

# Путь к каталогу templates относительно этого файла (app/templates)
templates = Jinja2Templates(directory="app/templates")


@router.get("/")
def projects_list(request: Request, db: Session = Depends(get_db)):
    """
    Страница 1 — список проектов.
    URL: GET /
    """
    # Загружаем все проекты из таблицы projects
    projects = db.query(Project).order_by(Project.id).all()
    # Отдаём HTML-шаблон со списком
    return templates.TemplateResponse(
        request=request,
        name="projects_list.html",
        context={"projects": projects},
    )


@router.get("/projects/{project_id}")
def project_detail(project_id: int, request: Request, db: Session = Depends(get_db)):
    """
    Страница 2 — страница проекта: name, owner и задачи этого project_id.
    URL: GET /projects/{project_id}
    """
    # Ищем проект по первичному ключу
    project = db.query(Project).filter(Project.id == project_id).first()
    if project is None:
        # Несуществующий id — ответ 404
        raise HTTPException(status_code=404, detail="Проект не найден")

    # Задачи только этого проекта (фильтрация по project_id)
    tasks = (
        db.query(Task)
        .filter(Task.project_id == project_id)
        .order_by(Task.id)
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="project_detail.html",
        context={"project": project, "tasks": tasks},
    )
