# This file defines the Pydantic schemas for the Category model.
# These schemas are used for data validation and serialization in API endpoints.
from pydantic import BaseModel


# Shared properties
class CategoryBase(BaseModel):
    name: str


# Properties to receive on item creation
class CategoryCreate(CategoryBase):
    pass


# Properties to return to client
class CategoryRead(CategoryBase):
    id: int

    class Config:
        from_attributes = True


# Properties to receive on item update
class CategoryUpdate(CategoryBase):
    pass