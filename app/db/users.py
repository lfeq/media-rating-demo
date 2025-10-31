from datetime import datetime
from typing import List, Optional

from sqlalchemy import Column, DateTime, String
from sqlmodel import Field, Relationship
from app.db.models import BaseModel
from app.db.rating import Rating


class User(BaseModel, table=True):
    __tablename__ = "users"

    username: str = Field(sa_column=Column(String, unique=False, index=True, nullable=False))
    email: str = Field(sa_column=Column(String, unique=True, index=True, nullable=False))
    password: str = Field(sa_column=Column(String, nullable=False))
    last_login_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(DateTime(timezone=False), nullable=True),
    )

    ratings: List["Rating"] = Relationship(back_populates="user")
