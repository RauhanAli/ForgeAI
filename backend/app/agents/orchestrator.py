from typing import Any

from langgraph.graph import END, StateGraph

from app.agents.nodes import (
    architecture_node,
    contract_node,
    deployment_node,
    documentation_node,
    planner_node,
    security_node,
    testing_node,
)
from app.agents.state import ForgeState
from app.core.logging import get_logger
from app.services.repository import repository_service

logger = get_logger(__name__)


def build_forge_graph() -> StateGraph:
    graph = StateGraph(ForgeState)

    graph.add_node("planner", planner_node)
    graph.add_node("architecture", architecture_node)
    graph.add_node("contract", contract_node)
    graph.add_node("testing", testing_node)
    graph.add_node("security", security_node)
    graph.add_node("deployment", deployment_node)
    graph.add_node("documentation", documentation_node)

    graph.set_entry_point("planner")
    graph.add_edge("planner", "architecture")
    graph.add_edge("architecture", "contract")
    graph.add_edge("contract", "testing")
    graph.add_edge("testing", "security")
    graph.add_edge("security", "deployment")
    graph.add_edge("deployment", "documentation")
    graph.add_edge("documentation", END)

    return graph


class ForgeAIOrchestrator:
    def __init__(self):
        self.graph = build_forge_graph().compile()

    async def run(
        self,
        project_id: int,
        workflow_id: int,
        user_id: int,
        name: str,
        requirements: str,
        chain: str = "base",
        auto_deploy: bool = False,
    ) -> dict[str, Any]:
        repo_path = repository_service.init_project_repo(project_id, name)

        initial_state: ForgeState = {
            "project_id": project_id,
            "workflow_id": workflow_id,
            "user_id": user_id,
            "name": name,
            "requirements": requirements,
            "chain": chain,
            "auto_deploy": auto_deploy,
            "repo_path": str(repo_path),
            "artifacts": [],
            "agent_logs": [],
            "errors": [],
        }

        logger.info("forge_pipeline_start", project_id=project_id, workflow_id=workflow_id)
        final_state = await self.graph.ainvoke(initial_state)
        logger.info(
            "forge_pipeline_complete",
            project_id=project_id,
            artifacts=len(final_state.get("artifacts", [])),
        )
        return dict(final_state)


async def run_forge_pipeline(**kwargs) -> dict[str, Any]:
    orchestrator = ForgeAIOrchestrator()
    return await orchestrator.run(**kwargs)
