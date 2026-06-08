# ForgeAI System Architecture

## Overview

ForgeAI is an autonomous Web3 software engineering platform. Users describe protocols in natural language; a multi-agent pipeline produces architecture, contracts, tests, audits, deployments, and documentation.

## Service Topology

```
Internet
    │
    ▼
┌─────────────┐
│  Next.js    │  :3000
│  Frontend   │
└──────┬──────┘
       │ REST
       ▼
┌─────────────┐
│  FastAPI    │  :8000
│  Gateway    │
└──────┬──────┘
       │
   ┌───┴───┐
   ▼       ▼
┌──────┐ ┌────────┐
│ PG   │ │ Redis  │
│ :5433│ │ :6380  │
└──────┘ └───┬────┘
             │
        ┌────▼────┐
        │ Celery  │
        │ Worker  │
        └────┬────┘
             │
        ┌────▼────────────┐
        │ LangGraph       │
        │ Orchestrator    │
        └────┬────────────┘
             │
    ┌────────┼────────┐
    ▼        ▼        ▼
 Docker   Workspace  LLM APIs
 Sandbox  (git repos)
```

## Database Schema

```
users
  └── projects
        ├── workflows
        │     ├── tasks
        │     ├── agent_executions
        │     └── artifacts
        ├── repositories
        └── deployments
```

### Key Tables

| Table | Purpose |
|-------|---------|
| `projects` | User protocol requests (requirements, chain, status) |
| `workflows` | Pipeline execution instances |
| `tasks` | Planner-generated task list |
| `agent_executions` | Per-agent run logs, token usage |
| `artifacts` | Generated files (contracts, docs, audit) |
| `repositories` | Local git workspace paths |
| `deployments` | On-chain deployment records |

## Agent Orchestration

LangGraph `StateGraph` with linear edges:

```
planner → architecture → contract → testing → security → deployment → documentation → END
```

### State (`ForgeState`)

Carries `requirements`, `repo_path`, `plan`, `contracts`, `tests`, `audit_report`, `deployment_result`, `artifacts`, and `agent_logs` across nodes.

### LLM Router

Routes by task complexity:

| Complexity | Model | Use Case |
|------------|-------|----------|
| `simple` | gpt-4o-mini | Planner decomposition |
| `complex` | Claude / gpt-4o | Architecture, contracts |
| `security` | gpt-4o | Audit report analysis |

Falls back to templates when API keys are unavailable.

## Sandbox Execution

Each testing/security task runs in an isolated container:

- Image: `forgeai-sandbox` (Foundry + Slither)
- Volume mount: project workspace → `/workspace`
- Fallback: local subprocess if Docker unavailable

Commands: `forge test`, `slither .`, `forge script ... --broadcast`

## Web3 Layer

| Service | Capability |
|---------|------------|
| `Web3Deployer` | Forge script deployment via sandbox |
| Chain support | Base, Ethereum, Arbitrum, Polygon (configurable RPC) |
| Verification | Explorer URL generation (Etherscan-compatible) |

Deployment requires `DEPLOYER_PRIVATE_KEY` in environment.

## Event Model (Future: Kafka)

Planned topics:

- `workflow.created`
- `task.started` / `task.completed`
- `artifact.generated`
- `deployment.completed`

Current implementation uses Celery task callbacks and PostgreSQL state.

## Memory Service

| Type | Storage | Content |
|------|---------|---------|
| Episodic | PostgreSQL | Previous project outcomes |
| Semantic | Qdrant (optional) | Code patterns, audit findings |
| User | PostgreSQL JSON | Coding preferences, stack choices |

## Security Considerations

1. **Sandbox isolation** — all tool execution in containers
2. **No mainnet by default** — testnet RPC URLs in config
3. **Human approval gate** (planned) — before mainnet deploy
4. **Private keys** — env-only, never persisted in DB
5. **JWT auth** — all API routes require authentication

## Production Checklist

- [ ] Rotate `SECRET_KEY` and deployer keys
- [ ] Enable HTTPS
- [ ] Add Alembic migrations
- [ ] Build and push `forgeai-sandbox` image
- [ ] Configure OpenTelemetry exporters
- [ ] Set up Temporal for durable workflows
- [ ] Enable Qdrant for semantic memory
- [ ] Add rate limiting on LLM calls
