from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

class TodoCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: Optional[str] = Field(default=None, min_length=0, max_length=500)
    completed: bool = False

class TodoUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=255)
    description: Optional[str] = Field(default=None, min_length=0, max_length=500)
    completed: Optional[bool] = None

class TodoResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    completed: bool
    created_at: str

    model_config = ConfigDict(from_attributes=True)