import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.db.models import BaseModel as DBBaseModel
from app.schemas.media_content import BaseMediaContent
from app.schemas.users import UserResponse


class BaseRating(DBBaseModel):
    id: uuid.UUID
    created_at: datetime
    score: int
    user_id: uuid.UUID
    media_content_id: uuid.UUID
    title: str
    description: str


class CreateRating(BaseModel):
    score: int = Field(..., ge=1, le=5, example=4)
    media_content_id: uuid.UUID = Field(
        ..., example="cfb6317f-75b4-4c34-8fa5-6b2faafe5a54"
    )
    title: str = Field(..., example="Loved the storytelling")
    description: str = Field(
        ...,
        example="Great pacing and character development throughout the experience.",
    )


class UpdateRating(BaseModel):
    title: str | None = Field(None, example="Adjusted thoughts after a rewatch")
    description: str | None = Field(
        None,
        example="After watching again, the pacing issues were more noticeable.",
    )
    score: int | None = Field(None, ge=1, le=5, example=3)


class RatingResponse(BaseModel):
    id: uuid.UUID = Field(..., example="7ff428ec-4bc2-4cb2-8979-38584c9381e9")
    created_at: datetime = Field(..., example="2024-04-05T09:00:00Z")
    score: int = Field(..., ge=1, le=5, example=4)
    title: str = Field(..., example="Loved the storytelling")
    description: str = Field(
        ..., example="Great pacing and character development throughout the experience."
    )
    user: Optional[UserResponse]
    media_content: Optional[BaseMediaContent]

    class Config:
        from_attributes = True
