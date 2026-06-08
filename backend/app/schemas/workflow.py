from datetime import datetime

from pydantic import BaseModel


class WorkflowStart(BaseModel):
    auto_deploy: bool = False


class TaskResponse(BaseModel):
    id: int
    agent_type: str
    name: str
    status: str
    order_index: int

    model_config = {"from_attributes": True}


class ArtifactResponse(BaseModel):
    id: int
    artifact_type: str
    name: str
    path: str | None
    content: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class WorkflowResponse(BaseModel):
    id: int
    project_id: int
    status: str
    current_agent: str | None
    celery_task_id: str | None
    plan: str | None
    error: str | None
    started_at: datetime | None
    completed_at: datetime | None
    tasks: list[TaskResponse] = []
    artifacts: list[ArtifactResponse] = []

    model_config = {"from_attributes": True}
