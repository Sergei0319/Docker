from sqlalchemy import Column, String, Integer, Float, Boolean
from database.database import Base
from sqlalchemy.sql import func
from sqlalchemy.types import DateTime

class Game(Base):
    __tablename__ = 'games'

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    genre = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    is_multiplayer = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
    discount = Column(Float, default=0.0)

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False)
    email = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True) 
    created_at = Column(DateTime, server_default=func.now())
