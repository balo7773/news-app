# This file defines the Pydantic schemas for the News model.
# It includes schemas for creating news items and for reading them with nested source/category info.
from datetime import datetime

from pydantic import BaseModel, HttpUrl

from .category import CategoryRead
from .source import SourceRead


# Shared properties
class NewsBase(BaseModel):
    title: str
    link: HttpUrl
    snippet: str | None = None
    published_at: datetime


# Properties to receive on item creation
# This will be used internally by our polling service
class NewsCreate(NewsBase):
    source_id: int
    category_id: int


# Properties to return to client
# This will be the main schema for our /news endpoint
class NewsRead(NewsBase):
    id: int
    source: SourceRead
    category: CategoryRead

    class Config:
        from_attributes = True