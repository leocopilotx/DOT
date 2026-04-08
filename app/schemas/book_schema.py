from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class BookBase(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    author: str = Field(min_length=1, max_length=255)
    publication_date: date
    summary: str = Field(min_length=1, max_length=2000)


class BookCreate(BookBase):
    pass


class BookRead(BookBase):
    id: int
    model_config = ConfigDict(from_attributes=True)
