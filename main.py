from enum import Enum
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(title="Game Store API (lesson)")

# --- Временные «базы данных» в памяти ---
users_db: dict[int, dict] = {}
games_db: dict[int, dict] = {}
reviews_db: dict[int, dict] = {}
orders_db: dict[int, dict] = {}

_user_id = 0
_game_id = 0
_review_id = 0
_order_id = 0


def _next_id(counter_name: str) -> int:
    global _user_id, _game_id, _review_id, _order_id
    if counter_name == "user":
        _user_id += 1
        return _user_id
    if counter_name == "game":
        _game_id += 1
        return _game_id
    if counter_name == "review":
        _review_id += 1
        return _review_id
    _order_id += 1
    return _order_id


# --- Схемы ---


class UserCreate(BaseModel):
    name: str
    email: str
    age: int = Field(ge=0)


class UserUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    age: Optional[int] = Field(default=None, ge=0)


class GameCreate(BaseModel):
    title: str
    genre: str
    developer: str
    price: float = Field(ge=0)


class GamePriceUpdate(BaseModel):
    price: float = Field(ge=0)


class ReviewCreate(BaseModel):
    game_id: int
    user_id: int
    text: str
    rating: int = Field(ge=1, le=5)


class ReviewTextUpdate(BaseModel):
    text: str


class OrderStatus(str, Enum):
    pending = "Ожидает оплаты"
    paid = "Оплачено"
    cancelled = "Отменён"


class OrderCreate(BaseModel):
    buyer_id: int
    game_ids: list[int] = Field(min_length=1)


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


def _get_user(user_id: int) -> dict:
    user = users_db.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return user


def _get_game(game_id: int) -> dict:
    game = games_db.get(game_id)
    if not game:
        raise HTTPException(status_code=404, detail="Игра не найдена")
    return game


def _get_review(review_id: int) -> dict:
    review = reviews_db.get(review_id)
    if not review:
        raise HTTPException(status_code=404, detail="Отзыв не найден")
    return review


def _get_order(order_id: int) -> dict:
    order = orders_db.get(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    return order


# ========== Блок 1: Пользователи ==========


@app.post("/users", status_code=201)
def register_user(user: UserCreate):
    """1. Зарегистрировать нового пользователя."""
    user_id = _next_id("user")
    record = {"id": user_id, **user.model_dump()}
    users_db[user_id] = record
    return record


@app.get("/users")
def list_users():
    """2. Список всех пользователей."""
    return {"users": list(users_db.values()), "count": len(users_db)}


@app.get("/users/{user_id}")
def get_user_profile(user_id: int):
    """3. Профиль пользователя по ID."""
    return _get_user(user_id)


@app.put("/users/{user_id}")
def update_user(user_id: int, data: UserUpdate):
    """4. Обновить данные пользователя."""
    user = _get_user(user_id)
    updates = data.model_dump(exclude_unset=True)
    user.update(updates)
    return user


@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    """5. Удалить (заблокировать) пользователя."""
    _get_user(user_id)
    removed = users_db.pop(user_id)
    return {"message": "Пользователь удалён", "user": removed}


# ========== Блок 2: Игры ==========


@app.post("/games", status_code=201)
def add_game(game: GameCreate):
    """6. Добавить игру в каталог."""
    game_id = _next_id("game")
    record = {"id": game_id, **game.model_dump()}
    games_db[game_id] = record
    return record


@app.get("/games")
def list_games(
    genre: Optional[str] = Query(None, description="Фильтр по жанру"),
    free_only: bool = Query(False, description="Только бесплатные игры"),
    max_price: Optional[float] = Query(None, ge=0, description="Цена не выше указанной"),
):
    """7–9. Список игр; фильтры: бесплатные, max_price, жанр."""
    items = list(games_db.values())
    if genre is not None:
        items = [g for g in items if g["genre"].lower() == genre.lower()]
    if free_only:
        items = [g for g in items if g["price"] == 0]
    if max_price is not None:
        items = [g for g in items if g["price"] <= max_price]
    return {"games": items, "count": len(items)}


@app.get("/games/{game_id}")
def get_game(game_id: int):
    """10. Карточка игры по ID."""
    return _get_game(game_id)


@app.put("/games/{game_id}/price")
def update_game_price(game_id: int, data: GamePriceUpdate):
    """11. Обновить стоимость игры."""
    game = _get_game(game_id)
    game["price"] = data.price
    return game


@app.delete("/games/{game_id}")
def delete_game(game_id: int):
    """12. Удалить игру из каталога."""
    _get_game(game_id)
    removed = games_db.pop(game_id)
    return {"message": "Игра удалена", "game": removed}


# ========== Блок 3: Отзывы ==========


@app.post("/reviews", status_code=201)
def create_review(review: ReviewCreate):
    """13. Опубликовать отзыв на игру."""
    _get_game(review.game_id)
    _get_user(review.user_id)
    review_id = _next_id("review")
    record = {"id": review_id, **review.model_dump()}
    reviews_db[review_id] = record
    return record


@app.get("/games/{game_id}/reviews")
def list_reviews_for_game(game_id: int):
    """14. Все отзывы на игру."""
    _get_game(game_id)
    items = [r for r in reviews_db.values() if r["game_id"] == game_id]
    return {"reviews": items, "count": len(items)}


@app.get("/users/{user_id}/reviews")
def list_reviews_by_user(user_id: int):
    """15. Все отзывы пользователя."""
    _get_user(user_id)
    items = [r for r in reviews_db.values() if r["user_id"] == user_id]
    return {"reviews": items, "count": len(items)}


@app.put("/reviews/{review_id}")
def edit_review(review_id: int, data: ReviewTextUpdate):
    """16. Редактировать текст отзыва."""
    review = _get_review(review_id)
    review["text"] = data.text
    return review


@app.delete("/reviews/{review_id}")
def delete_review(review_id: int):
    """17. Удалить отзыв (модерация)."""
    _get_review(review_id)
    removed = reviews_db.pop(review_id)
    return {"message": "Отзыв удалён", "review": removed}


# ========== Блок 4: Заказы ==========


@app.post("/orders", status_code=201)
def create_order(order: OrderCreate):
    """18. Создать заказ (покупатель + список ID игр)."""
    _get_user(order.buyer_id)
    for gid in order.game_ids:
        _get_game(gid)
    order_id = _next_id("order")
    record = {
        "id": order_id,
        "buyer_id": order.buyer_id,
        "game_ids": order.game_ids,
        "status": OrderStatus.pending.value,
    }
    orders_db[order_id] = record
    return record


@app.get("/users/{user_id}/orders")
def list_user_orders(user_id: int):
    """19. История заказов пользователя."""
    _get_user(user_id)
    items = [o for o in orders_db.values() if o["buyer_id"] == user_id]
    return {"orders": items, "count": len(items)}


@app.put("/orders/{order_id}/status")
def update_order_status(order_id: int, data: OrderStatusUpdate):
    """20. Изменить статус заказа."""
    order = _get_order(order_id)
    order["status"] = data.status.value
    return order
