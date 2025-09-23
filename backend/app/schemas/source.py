# This file defines the Pydantic schemas for the Source model.
# These schemas are used for data validation and serialization in API endpoints.
from pydantic import BaseModel, HttpUrl


# Shared properties
class SourceBase(BaseModel):
    name: str
    url: HttpUrl


# Properties to receive on item creation
class SourceCreate(SourceBase):
    pass


# Properties to return to client
class SourceRead(SourceBase):
    id: int

    class Config:
        from_attributes = True


# Properties to receive on item update
class SourceUpdate(SourceBase):
    pass