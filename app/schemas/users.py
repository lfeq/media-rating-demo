import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class BaseUser(BaseModel):
    id: uuid.UUID = Field(..., example="d290f1ee-6c54-4b01-90e6-d701748f0851")
    username: str = Field(..., example="demo_user")
    email: EmailStr = Field(..., example="demo@example.com")


class CreateUser(BaseModel):
    username: str = Field(..., example="demo_user")
    email: EmailStr = Field(..., example="demo@example.com")
    password: str = Field(..., min_length=8, example="S3cretPass!")


class User(BaseUser):
    last_login_at: Optional[datetime] = Field(
        default=None, example="2024-04-01T12:30:00Z"
    )

    class Config:
        from_attributes = True


class UserResponse(BaseUser):
    last_login_at: Optional[datetime] = Field(
        default=None, example="2024-04-01T12:30:00Z"
    )


class LoginRequest(BaseModel):
    email: EmailStr = Field(..., example="demo@example.com")
    password: str = Field(..., example="S3cretPass!")


class UpdateUser(BaseModel):
    username: Optional[str] = Field(None, example="updated_user")
    email: Optional[EmailStr] = Field(None, example="new_email@example.com")
    password: Optional[str] = Field(None, min_length=8, example="N3wPass123!")
