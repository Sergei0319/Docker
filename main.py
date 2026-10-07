from fastapi import FastAPI
from routers import games, users


app = FastAPI(title="Мой самый крутой магазин игр!")

app.include_router(games.router, tags=["games"])
app.include_router(users.router, tags=["users"])

@app.get("/")
def root():
    return {"message": "Сервер запущен, база данных подключена!"}