from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.deps import get_current_user
from app.database import get_db
from app.models.project import Project, ProjectStatus
from app.models.user import User
from app.models.workflow import Workflow, WorkflowStatus
from app.schemas.workflow import WorkflowResponse, WorkflowStart
from app.tasks.workflow_tasks import run_workflow_task

router = APIRouter()


@router.post("/projects/{project_id}/start", response_model=WorkflowResponse)
async def start_workflow(
    project_id: int,
    data: WorkflowStart,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Project).where(Project.id == project_id, Project.owner_id == user.id)
    )
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    workflow = Workflow(
        project_id=project.id,
        status=WorkflowStatus.PENDING.value,
    )
    db.add(workflow)
    project.status = ProjectStatus.RUNNING.value
    await db.flush()

    task = run_workflow_task.delay(
        workflow_id=workflow.id,
        project_id=project.id,
        user_id=user.id,
        auto_deploy=data.auto_deploy,
    )
    workflow.celery_task_id = task.id
    await db.flush()
    await db.refresh(workflow)
    
    # Reload workflow with relationships to avoid ResponseValidationError (MissingGreenlet)
    result = await db.execute(
        select(Workflow)
        .options(selectinload(Workflow.tasks), selectinload(Workflow.artifacts))
        .where(Workflow.id == workflow.id)
    )
    workflow = result.scalar_one()
    
    return workflow


@router.get("/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(
    workflow_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Workflow)
        .options(selectinload(Workflow.tasks), selectinload(Workflow.artifacts))
        .join(Project)
        .where(Workflow.id == workflow_id, Project.owner_id == user.id)
    )
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return workflow


@router.get("/projects/{project_id}/latest", response_model=WorkflowResponse)
async def get_latest_workflow(
    project_id: int,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Workflow)
        .options(selectinload(Workflow.tasks), selectinload(Workflow.artifacts))
        .join(Project)
        .where(Project.id == project_id, Project.owner_id == user.id)
        .order_by(Workflow.created_at.desc())
        .limit(1)
    )
    workflow = result.scalar_one_or_none()
    if not workflow:
        raise HTTPException(status_code=404, detail="No workflow found")
    return workflow
