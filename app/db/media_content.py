from enum import Enum
from typing import Annotated, Optional, TYPE_CHECKING, List
from pydantic import AnyUrl, StringConstraints
from sqlalchemy import Column, Float, String, Text, Enum as SAEnum
from sqlmodel import Field, SQLModel, Relationship

from app.db.models import BaseModel

if TYPE_CHECKING:
    from app.db.rating import Rating


class MediaCategory(str, Enum):
    video = "video"
    artwork = "artwork"
    music = "music"
    game = "game"


class MediaContent(BaseModel, table=True):
    __tablename__ = "media_content"

    title: Annotated[str, StringConstraints(min_length=1, max_length=200)] = Field(
        index=True, nullable=False
    )
    description: Optional[str] = Field(default=None, sa_column=Column(Text))
    category: MediaCategory = Field(
        sa_column=Column(SAEnum(MediaCategory), nullable=False, index=True)
    )
    thumbnail_url: Optional[AnyUrl] = Field(
        default=None, sa_column=Column(String(2048))
    )
    content_url: AnyUrl = Field(
        sa_column=Column(String(2048), nullable=False, unique=True)
    )
    average_rating: Optional[float] = Field(
        default=None,
        sa_column=Column(Float, nullable=True),
    )
    ratings: List["Rating"] = Relationship(back_populates="media_content")
