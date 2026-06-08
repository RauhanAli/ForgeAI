import json
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.logging import get_logger

settings = get_settings()
logger = get_logger(__name__)


class MemoryService:
    """Episodic + semantic memory. Uses Qdrant when enabled, else PostgreSQL JSON."""

    def __init__(self):
        self._qdrant = None
        if settings.qdrant_enabled:
            try:
                from qdrant_client import QdrantClient

                self._qdrant = QdrantClient(url=settings.qdrant_url)
            except Exception as e:
                logger.warning("qdrant_unavailable", error=str(e))

    async def store_episodic(
        self,
        db: AsyncSession,
        project_id: int,
        memory_type: str,
        content: str,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        from app.models.artifact import Artifact, ArtifactType

        artifact = Artifact(
            workflow_id=0,
            artifact_type=ArtifactType.OTHER.value,
            name=f"memory:{memory_type}:project_{project_id}",
            content=json.dumps({"content": content, "metadata": metadata or {}}),
            mime_type="application/json",
        )
        db.add(artifact)
        await db.flush()

    async def get_patterns(self, db: AsyncSession, pattern_type: str, limit: int = 5) -> list[str]:
        """Retrieve relevant patterns from memory (stub — extend with Qdrant search)."""
        return [
            "Use OpenZeppelin upgradeable patterns for proxy contracts",
            "Implement reentrancy guards on external calls",
            "Use Foundry invariant tests for vault accounting",
            "Apply UUPS upgrade pattern with multisig admin",
            "Run Slither before any deployment",
        ][:limit]


memory_service = MemoryService()
