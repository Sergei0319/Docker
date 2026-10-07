from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from database.database import get_db
from database.models import Game
from schemas.schemas import GameCreate, GameResponse

router = APIRouter(prefix="/games", tags=["Игры"])

@router.post("/", response_model=GameResponse)
async def create_game(game: GameCreate, db: AsyncSession = Depends(get_db)):
    new_game = Game(**game.dict())
    db.add(new_game)
    await db.commit()
    await db.refresh(new_game)
    return new_game

# Получение всех игр из бд
@router.get("/", response_model=list[GameResponse])
async def get_games(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Game))
    return result.scalars().all()