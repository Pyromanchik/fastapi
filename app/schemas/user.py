from datetime import datetime

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1)


class LoginResponse(BaseModel):
    access_token: str


class UserCreate(BaseModel):
    username: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=1)
    group: str = Field(..., pattern="^(user|admin)$")


class UserUpdate(BaseModel):
    password: str | None = Field(None, min_length=1)
    group: str | None = Field(None, pattern="^(user|admin)$")


class UserResponse(BaseModel):
    id: int
    username: str
    group: str
    created_at: datetime

    model_config = {"from_attributes": True}
