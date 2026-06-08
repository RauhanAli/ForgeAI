from enum import Enum

from langchain_anthropic import ChatAnthropic
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.config import get_settings

settings = get_settings()


class TaskComplexity(str, Enum):
    SIMPLE = "simple"
    COMPLEX = "complex"
    SECURITY = "security"


class LLMRouter:
    """Route tasks to appropriate models based on complexity."""

    def __init__(self):
        self._openai: BaseChatModel | None = None
        self._anthropic: BaseChatModel | None = None

    def _get_openai(self, model: str) -> BaseChatModel:
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY not configured")
        return ChatOpenAI(model=model, api_key=settings.openai_api_key, temperature=0.2)

    def _get_anthropic(self, model: str) -> BaseChatModel:
        if not settings.anthropic_api_key:
            raise ValueError("ANTHROPIC_API_KEY not configured")
        return ChatAnthropic(model=model, api_key=settings.anthropic_api_key, temperature=0.2)

    def get_model(self, complexity: TaskComplexity) -> BaseChatModel:
        if complexity == TaskComplexity.SECURITY:
            return self._get_openai(settings.model_security)
        if complexity == TaskComplexity.COMPLEX:
            if settings.anthropic_api_key:
                return self._get_anthropic(settings.model_complex)
            return self._get_openai(settings.model_complex)
        return self._get_openai(settings.model_simple)

    async def complete(
        self,
        system_prompt: str,
        user_prompt: str,
        complexity: TaskComplexity = TaskComplexity.COMPLEX,
    ) -> tuple[str, str]:
        """Returns (content, model_name)."""
        model = self.get_model(complexity)
        model_name = getattr(model, "model_name", None) or getattr(model, "model", "unknown")
        messages = [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
        response = await model.ainvoke(messages)
        return str(response.content), str(model_name)


llm_router = LLMRouter()
