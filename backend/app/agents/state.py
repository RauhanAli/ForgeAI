from typing import Any, TypedDict


class ForgeState(TypedDict, total=False):
    project_id: int
    workflow_id: int
    user_id: int
    name: str
    requirements: str
    chain: str
    auto_deploy: bool
    repo_path: str

    plan: dict[str, Any]
    tasks: list[dict[str, Any]]
    current_agent: str
    errors: list[str]

    architecture_docs: dict[str, str]
    contracts: dict[str, str]
    tests: dict[str, str]
    audit_report: str
    deployment_result: dict[str, Any]
    documentation: dict[str, str]

    artifacts: list[dict[str, Any]]
    agent_logs: list[dict[str, Any]]
