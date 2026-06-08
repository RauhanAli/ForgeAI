from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
        protected_namespaces=("settings_",),
    )

    app_name: str = "ForgeAI"
    debug: bool = False
    secret_key: str = "change-me"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7

    database_url: str = "postgresql+asyncpg://forgeai:forgeai@localhost:5433/forgeai"
    database_url_sync: str = "postgresql://forgeai:forgeai@localhost:5433/forgeai"

    redis_url: str = "redis://localhost:6380/0"
    celery_broker_url: str = "redis://localhost:6380/1"
    celery_result_backend: str = "redis://localhost:6380/2"

    openai_api_key: str = ""
    anthropic_api_key: str = ""
    google_api_key: str = ""
    default_llm_provider: str = "openai"

    model_simple: str = "gpt-4o-mini"
    model_complex: str = "gpt-4o"
    model_security: str = "gpt-4o"

    base_rpc_url: str = "https://sepolia.base.org"
    base_chain_id: int = 84532
    deployer_private_key: str = ""
    etherscan_api_key: str = ""

    sandbox_enabled: bool = True
    sandbox_image: str = "forgeai-sandbox:latest"
    workspace_root: str = "/app/workspaces"

    qdrant_url: str = "http://localhost:6333"
    qdrant_enabled: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
