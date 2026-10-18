# Файл app/routes/tasks.py
# Страницы 3–5: список задач (фильтр project_id), карточка задачи, создание и обновление done.

# Optional — project_id в query может отсутствовать
from typing import Optional

# APIRouter, Form — данные HTML-форм (application/x-www-form-urlencoded)
from fastapi import APIRouter, Depends, Form, HTTPException, Request

# RedirectResponse — редирект после POST (PRG pattern)
from fastapi.responses import RedirectResponse

# Jinja2Templates для HTML
from fastapi.templating import Jinja2Templates

# Session ORM; joinedload — подгрузка project одним запросом (без N+1 в шаблоне)
from sqlalchemy.orm import Session, joinedload

# Подключение к БД
from app.database import get_db

# Модели
from app.models import Project, Task

# Роутер задач
router = APIRouter(prefix="/tasks", tags=["tasks"])

# Шаблоны Jinja2
templates = Jinja2Templates(directory="app/templates")


@router.get("")
def tasks_list(request: Request, db: Session = Depends(get_db)):
    """
    Страница 3 — список всех задач или фильтр по project_id (?project_id=1).
    URL: GET /tasks
    """
    # Читаем query вручную: пустая строка project_id= не должна давать 422 от FastAPI
    raw_project_id = request.query_params.get("project_id")
    project_id: Optional[int] = None
    if raw_project_id is not None and str(raw_project_id).strip() != "":
        try:
            project_id = int(raw_project_id)
        except ValueError:
            project_id = None

    # Базовый запрос ко всем задачам с eager-load связанного проекта
    query = db.query(Task).options(joinedload(Task.project)).order_by(Task.id)

    # Если передан project_id — фильтруем (требование билета)
    if project_id is not None:
        query = query.filter(Task.project_id == project_id)

    # Выполняем запрос
    tasks = query.all()

    # Список проектов для выпадающего фильтра в шаблоне
    projects = db.query(Project).order_by(Project.id).all()

    return templates.TemplateResponse(
        request=request,
        name="tasks_list.html",
        context={
            "tasks": tasks,
            "projects": projects,
            "filter_project_id": project_id,
        },
    )


@router.get("/new")
def task_new_form(request: Request, db: Session = Depends(get_db)):
    """
    Страница 5 (часть 1) — форма создания новой задачи.
    URL: GET /tasks/new
    """
    # Для select «проект» нужен список всех projects
    projects = db.query(Project).order_by(Project.id).all()

    return templates.TemplateResponse(
        request=request,
        name="task_new.html",
        context={"projects": projects, "error": None},
    )


@router.post("/new")
def task_create(
    request: Request,
    db: Session = Depends(get_db),
    title: str = Form(...),
    project_id: int = Form(...),
    done: Optional[str] = Form(None),
):
    """
    Страница 5 (часть 2) — обработка POST формы создания задачи.
    URL: POST /tasks/new
    """
    # Убираем пробелы по краям заголовка
    title = title.strip()
    if not title:
        # Пустой title — снова показываем форму с ошибкой
        projects = db.query(Project).order_by(Project.id).all()
        return templates.TemplateResponse(
            request=request,
            name="task_new.html",
            context={"projects": projects, "error": "Введите название задачи"},
            status_code=400,
        )

    # Проверяем, что project_id существует
    project = db.query(Project).filter(Project.id == project_id).first()
    if project is None:
        projects = db.query(Project).order_by(Project.id).all()
        return templates.TemplateResponse(
            request=request,
            name="task_new.html",
            context={"projects": projects, "error": "Выберите существующий проект"},
            status_code=400,
        )

    # Checkbox «done» приходит только если отмечен
    is_done = done == "on"

    # Создаём запись Task
    task = Task(title=title, done=is_done, project_id=project_id)
    db.add(task)
    db.commit()
    db.refresh(task)

    # После создания переходим на страницу задачи
    return RedirectResponse(url=f"/tasks/{task.id}", status_code=303)


@router.get("/{task_id}")
def task_detail(task_id: int, request: Request, db: Session = Depends(get_db)):
    """
    Страница 4 — просмотр одной задачи.
    URL: GET /tasks/{task_id}
    """
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")

    return templates.TemplateResponse(
        request=request,
        name="task_detail.html",
        context={"task": task},
    )


@router.post("/{task_id}/toggle-done")
def task_toggle_done(task_id: int, db: Session = Depends(get_db)):
    """
    Обновление статуса done (требование билета) — переключение выполнено/не выполнено.
    URL: POST /tasks/{task_id}/toggle-done
    """
    task = db.query(Task).filter(Task.id == task_id).first()
    if task is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")

    # Инвертируем boolean done
    task.done = not task.done
    db.commit()

    # Возвращаем пользователя на страницу задачи
    return RedirectResponse(url=f"/tasks/{task_id}", status_code=303)
