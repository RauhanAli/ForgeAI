# ForgeAI

**Codename: ForgeAI** — An autonomous software engineering platform with Web3 capabilities.

Say *"Build an ERC4626 vault on Base"* and ForgeAI plans architecture, generates smart contracts, writes Foundry tests, runs security analysis, deploys to testnet, and produces documentation — without manually coding every step.

## Architecture

```
Frontend (Next.js)
       │
       ▼
Gateway API (FastAPI)
       │
       ▼
Orchestrator (LangGraph)
       │
 ┌─────┼─────┬─────┬─────┬─────┐
 ▼     ▼     ▼     ▼     ▼     ▼
Planner Arch  Contract Test Security Deploy Docs
       │
       ▼
Execution Workers (Celery + Docker Sandbox)
       │
       ▼
PostgreSQL · Redis · Qdrant (optional)
```

### Agent Pipeline

| Agent | Output |
|-------|--------|
| **Planner** | Task decomposition, dependency graph |
| **Architecture** | `docs/architecture.md`, `sequence.md`, `threat-model.md` |
| **Contract** | Solidity contracts (OpenZeppelin patterns) |
| **Testing** | Foundry unit, fuzz, invariant tests |
| **Security** | Slither + LLM audit report |
| **Deployment** | Forge script deploy to Base/Ethereum/Arbitrum/Polygon |
| **Documentation** | README, project docs |

## Quick Start

```bash
cd forgeai
cp .env.example .env
# Set OPENAI_API_KEY (optional — falls back to templates without it)

docker compose up -d
```

- **Frontend:** http://localhost:3000
- **API docs:** http://localhost:8000/docs
- **Postgres:** localhost:5433
- **Redis:** localhost:6380

### Local Development

**Backend:**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

**Celery worker:**
```bash
celery -A app.tasks.celery_app worker --loglevel=info
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

**Sandbox image (for forge test / slither in Docker):**
```bash
docker build -t forgeai-sandbox:latest ./sandbox
```

## Example Usage

1. Register at http://localhost:3000/register
2. Create a project with requirements:
   ```
   Build an ERC4626 vault.
   Requirements:
   - Upgradeable (UUPS)
   - Multi-sig admin
   - Base chain
   - Foundry tests
   - Audit report
   ```
3. Click **Run Pipeline** — agents execute sequentially
4. View generated artifacts: contracts, tests, architecture docs, audit report

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Create account |
| POST | `/api/v1/auth/login` | Get JWT token |
| POST | `/api/v1/projects` | Create project |
| GET | `/api/v1/projects` | List projects |
| POST | `/api/v1/workflows/projects/{id}/start` | Start agent pipeline |
| GET | `/api/v1/workflows/projects/{id}/latest` | Get workflow status + artifacts |

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | Next.js 15, React 19, Tailwind CSS |
| Backend | FastAPI, SQLAlchemy 2, Pydantic |
| Agents | LangGraph, LangChain (OpenAI, Anthropic) |
| Queue | Celery + Redis |
| Database | PostgreSQL 16 |
| Sandbox | Docker + Foundry image |
| Web3 | Web3.py, Forge deploy scripts |

## Project Structure

```
forgeai/
├── backend/app/
│   ├── agents/          # LangGraph orchestrator + agent nodes
│   ├── api/v1/          # REST API
│   ├── models/          # PostgreSQL models
│   ├── services/        # LLM router, sandbox, repo, web3
│   ├── tasks/           # Celery workflow tasks
│   └── templates/       # Contract & test templates
├── frontend/src/        # Next.js dashboard
├── sandbox/             # Docker image for forge/slither
└── docs/                # Architecture documentation
```

## Roadmap

- [ ] Temporal for durable workflows + human approval gates
- [ ] Kafka event bus for multi-consumer fan-out
- [ ] Qdrant semantic memory for code patterns
- [ ] GitHub PR creation via Repository Service
- [ ] OpenTelemetry + Prometheus observability
- [ ] Multi-model router (Qwen, Claude, GPT, Gemini)

## License

MIT
