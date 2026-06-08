from datetime import datetime

from pydantic import BaseModel, Field


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str | None = None
    requirements: str = Field(min_length=10)
    chain: str = "base"


class ProjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    requirements: str | None = None
    chain: str | None = None


class ProjectResponse(BaseModel):
    id: int
    name: str
    description: str | None
    requirements: str
    chain: str
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
