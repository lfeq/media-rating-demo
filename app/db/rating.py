import uuid
from typing import Annotated, Optional, TYPE_CHECKING
from pydantic import StringConstraints
from sqlalchemy import CheckConstraint, Column, Text
from sqlmodel import Field, Relationship
from app.db.models import BaseModel

if TYPE_CHECKING:
    from app.db.users import User
    from app.db.media_content import MediaContent

class Rating(BaseModel, table=True):
    __tablename__ = "ratings"

    __table_args__ = (
        CheckConstraint("score >= 1 AND score <= 5", name="rating_score_check"),
    )

    score: int = Field(nullable=False, ge=1, le=5)
    user_id: uuid.UUID = Field(foreign_key="users.id", nullable=False, index=True)
    media_content_id: uuid.UUID = Field(foreign_key="media_content.id", nullable=False, index=True)
    title: Annotated[str, StringConstraints(min_length=1, max_length=200)] = Field(
        index=True, nullable=False
    )
    description: Optional[str] = Field(default=None, sa_column=Column(Text))

    user: Optional["User"] = Relationship(back_populates="ratings")
    media_content: Optional["MediaContent"] = Relationship(back_populates="ratings")