# Билет № 3 — «Тудушник с проектами»

Веб-приложение на **FastAPI** + **PostgreSQL**, сборка **Docker** (multi-stage) и запуск через **docker-compose** с томом `pgdata`.

---

## Шаг 1. Проектирование БД и страниц

### Таблицы PostgreSQL

| Таблица `projects` | Тип | Описание |
|---------------------|-----|----------|
| `id` | SERIAL PK | Идентификатор проекта |
| `name` | VARCHAR | Название |
| `owner` | VARCHAR | Владелец |

| Таблица `tasks` | Тип | Описание |
|-----------------|-----|----------|
| `id` | SERIAL PK | Идентификатор задачи |
| `title` | VARCHAR | Заголовок |
| `done` | BOOLEAN | Выполнена или нет |
| `project_id` | INTEGER FK → `projects.id` | Связь с проектом |

Связь: **один проект — много задач** (`tasks.project_id` с `ON DELETE CASCADE`).

### Пять страниц и эндпоинты

| № | Страница | Метод | URL | Действие |
|---|----------|-------|-----|----------|
| 1 | Список проектов | GET | `/` | Все записи из `projects` |
| 2 | Страница проекта | GET | `/projects/{project_id}` | Проект + задачи с этим `project_id` |
| 3 | Список задач | GET | `/tasks` | Все задачи; фильтр `?project_id=` |
| 4 | Страница задачи | GET | `/tasks/{task_id}` | Одна задача, ссылка на проект |
| 4b | Обновление `done` | POST | `/tasks/{task_id}/toggle-done` | Переключение статуса |
| 5 | Создание задачи | GET | `/tasks/new` | Форма |
| 5b | Создание задачи | POST | `/tasks/new` | INSERT в `tasks` |

---

## Шаг 2. Приложение FastAPI

Структура каталогов:

```
app/
  main.py          — точка входа, startup (create_all + seed)
  database.py      — engine, SessionLocal, get_db
  models.py        — Project, Task
  seed.py          — демо-данные при первом запуске
  routes/
    projects.py    — страницы 1–2
    tasks.py       — страницы 3–5, фильтр, toggle done
  templates/       — HTML (Jinja2)
  static/style.css — стили
```

Подключение к БД: переменная окружения `DATABASE_URL` (в compose указывается для сервиса `app`).

Локальный запуск без Docker (нужен PostgreSQL на `localhost:5432` с учётными данными из `docker-compose.yml`):

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set DATABASE_URL=postgresql://todo_user:todo_pass@localhost:5432/todo_db
uvicorn app.main:app --reload
```

---

## Шаг 3. Docker и docker-compose

### Multi-stage Dockerfile

1. **builder** — `pip install` зависимостей в `/install`.
2. **runtime** — slim-образ, копирование пакетов и кода, `uvicorn app.main:app`.

### `.dockerignore`

Исключает `.git`, venv, `__pycache__`, README — меньше контекст сборки.

### `docker-compose.yml`

- **db** — `postgres:16-alpine`, том **`pgdata`**, healthcheck.
- **app** — сборка из Dockerfile, порт **8000**, `depends_on` с `condition: service_healthy`.

### Запуск

```bash
docker compose up --build
```

Откройте в браузере: [http://localhost:8000](http://localhost:8000)

Остановка:

```bash
docker compose down
```

Данные БД сохраняются в томе `pgdata`. Полное удаление данных:

```bash
docker compose down -v
```

### Git

```bash
git init
git add .
git commit -m "Билет 3: тудушник с проектами (FastAPI, PostgreSQL, Docker)"
```

---

## Комментарии в коде

В каждом файле проекта есть заголовок с назначением файла; в Python-модулях и конфигурации добавлены построчные комментарии для разбора на защите.
