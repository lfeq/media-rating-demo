import uuid
from datetime import datetime

from pydantic import AnyUrl, BaseModel, Field

from app.db.media_content import MediaCategory
from app.db.models import BaseModel as DBBaseModel


class BaseMediaContent(DBBaseModel):
    id: uuid.UUID = Field(..., example="9a11a1c5-9b61-4d5b-afc8-97f97e523182")
    title: str = Field(..., example="The Legend of Python")
    description: str = Field(..., example="An epic adventure into async APIs.")
    category: MediaCategory = Field(..., example=MediaCategory.game.value)
    thumbnail_url: AnyUrl = Field(
        ..., example="https://cdn.example.com/thumbnails/python-legend.jpg"
    )
    content_url: AnyUrl = Field(
        ..., example="https://cdn.example.com/content/python-legend.mp4"
    )
    created_at: datetime = Field(..., example="2024-04-01T12:30:00Z")
    average_rating: float | None = Field(default=None, example=4.5)


class CreateMediaContent(BaseModel):
    title: str = Field(..., example="The Legend of Python")
    description: str = Field(..., example="An epic adventure into async APIs.")
    category: MediaCategory = Field(..., example=MediaCategory.game.value)
    thumbnail_url: AnyUrl = Field(
        ..., example="https://cdn.example.com/thumbnails/python-legend.jpg"
    )
    content_url: AnyUrl = Field(
        ..., example="https://cdn.example.com/content/python-legend.mp4"
    )


class UpdateMediaContent(BaseModel):
    title: str | None = Field(None, example="The Legend of Python: Redux")
    description: str | None = Field(
        None, example="Updated description highlighting new chapters."
    )
    category: MediaCategory | None = Field(None, example=MediaCategory.video.value)
    thumbnail_url: AnyUrl | None = Field(
        None, example="https://cdn.example.com/thumbnails/python-legend-v2.jpg"
    )
    content_url: AnyUrl | None = Field(
        None, example="https://cdn.example.com/content/python-legend-v2.mp4"
    )
