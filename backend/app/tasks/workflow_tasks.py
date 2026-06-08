import asyncio
import json
from datetime import datetime, timezone

from sqlalchemy import select

from app.agents.orchestrator import run_forge_pipeline
from app.database import SyncSessionLocal
from app.models.artifact import Artifact
from app.models.execution import AgentExecution, ExecutionStatus
from app.models.project import Project, ProjectStatus
from app.models.repository import Repository
from app.models.task import Task, TaskStatus
from app.models.workflow import Workflow, WorkflowStatus
from app.tasks.celery_app import celery_app


@celery_app.task(bind=True, name="run_workflow")
def run_workflow_task(
    self,
    workflow_id: int,
    project_id: int,
    user_id: int,
    auto_deploy: bool = False,
):
    db = SyncSessionLocal()
    try:
        workflow = db.get(Workflow, workflow_id)
        project = db.get(Project, project_id)
        if not workflow or not project:
            return {"error": "Workflow or project not found"}

        workflow.status = WorkflowStatus.RUNNING.value
        workflow.started_at = datetime.now(timezone.utc)
        db.commit()

        final_state = asyncio.run(
            run_forge_pipeline(
                project_id=project_id,
                workflow_id=workflow_id,
                user_id=user_id,
                name=project.name,
                requirements=project.requirements,
                chain=project.chain,
                auto_deploy=auto_deploy,
            )
        )

        _persist_results(db, workflow, project, final_state)
        workflow.status = WorkflowStatus.COMPLETED.value
        workflow.completed_at = datetime.now(timezone.utc)
        workflow.plan = json.dumps(final_state.get("plan", {}))
        workflow.current_agent = "documentation"
        project.status = ProjectStatus.COMPLETED.value
        db.commit()
        return {"status": "completed", "workflow_id": workflow_id}
    except Exception as e:
        if workflow := db.get(Workflow, workflow_id):
            workflow.status = WorkflowStatus.FAILED.value
            workflow.error = str(e)
            workflow.completed_at = datetime.now(timezone.utc)
        if project := db.get(Project, project_id):
            project.status = ProjectStatus.FAILED.value
        db.commit()
        raise
    finally:
        db.close()


def _persist_results(db, workflow: Workflow, project: Project, state: dict) -> None:
    plan = state.get("plan", {})
    for i, task_def in enumerate(plan.get("tasks", [])):
        task = Task(
            workflow_id=workflow.id,
            agent_type=task_def.get("agent", "unknown"),
            name=task_def.get("name", f"Task {i}"),
            description=task_def.get("description"),
            status=TaskStatus.COMPLETED.value,
            order_index=i,
        )
        db.add(task)

    for log in state.get("agent_logs", []):
        execution = AgentExecution(
            workflow_id=workflow.id,
            agent_type=log.get("agent", "unknown"),
            status=ExecutionStatus.COMPLETED.value,
            model_used=log.get("model"),
            logs=log.get("message"),
            completed_at=datetime.now(timezone.utc),
        )
        db.add(execution)

    for art in state.get("artifacts", []):
        artifact = Artifact(
            workflow_id=workflow.id,
            artifact_type=art.get("artifact_type", "other"),
            name=art.get("name", "artifact"),
            path=art.get("path"),
            content=art.get("content"),
        )
        db.add(artifact)

    repo_path = state.get("repo_path")
    if repo_path:
        existing = db.execute(
            select(Repository).where(Repository.project_id == project.id)
        ).scalar_one_or_none()
        if not existing:
            repo = Repository(
                project_id=project.id,
                local_path=repo_path,
                branch="main",
            )
            db.add(repo)

    db.flush()
