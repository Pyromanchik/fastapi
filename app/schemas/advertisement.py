from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class AdvertisementCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str | None = Field(None, max_length=5000)
    price: float = Field(..., gt=0)
    author: str = Field(..., min_length=1, max_length=100)

    @field_validator("title", "author")
    @classmethod
    def strip_values(cls, v: str) -> str:
        return v.strip()


class AdvertisementUpdate(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = Field(None, max_length=5000)
    price: float | None = Field(None, gt=0)
    author: str | None = Field(None, min_length=1, max_length=100)

    @field_validator("title", "author")
    @classmethod
    def strip_values(cls, v: str | None) -> str | None:
        if v is None:
            return v
        return v.strip()


class AdvertisementResponse(BaseModel):
    id: int
    title: str
    description: str | None
    price: float
    author: str
    created_at: datetime

    model_config = {"from_attributes": True}
