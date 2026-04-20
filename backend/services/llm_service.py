from typing import List, Dict, Any, Optional, AsyncGenerator
from enum import Enum

from config import settings
from .providers.base_provider import BaseProvider
from .providers.openai_provider import OpenAIProvider
from .providers.anthropic_provider import AnthropicProvider
from .providers.google_provider import GoogleProvider
from .providers.cohere_provider import CohereProvider


class ProviderType(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    COHERE = "cohere"


class LLMService:
    """Service for managing LLM provider interactions"""

    def __init__(self):
        self._providers: Dict[ProviderType, BaseProvider] = {}
        self._initialize_providers()

    def _initialize_providers(self):
        """Initialize all available providers"""
        if settings.OPENAI_API_KEY:
            self._providers[ProviderType.OPENAI] = OpenAIProvider(
                settings.OPENAI_API_KEY,
                settings.DEFAULT_MODEL
            )

        if settings.ANTHROPIC_API_KEY:
            self._providers[ProviderType.ANTHROPIC] = AnthropicProvider(
                settings.ANTHROPIC_API_KEY
            )

        if settings.GOOGLE_API_KEY:
            self._providers[ProviderType.GOOGLE] = GoogleProvider(
                settings.GOOGLE_API_KEY
            )

        if settings.COHERE_API_KEY:
            self._providers[ProviderType.COHERE] = CohereProvider(
                settings.COHERE_API_KEY
            )

    def get_provider(self, provider_type: Optional[ProviderType] = None) -> BaseProvider:
        """Get a provider instance"""
        if provider_type is None:
            provider_type = ProviderType(settings.DEFAULT_PROVIDER)

        if provider_type not in self._providers:
            raise ValueError(f"Provider {provider_type} not configured")

        return self._providers[provider_type]

    def list_available_providers(self) -> List[Dict[str, str]]:
        """List all configured providers"""
        return [
            {"name": p.value, "configured": True}
            for p in self._providers.keys()
        ]

    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        provider_type: Optional[ProviderType] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate a response using the specified provider"""
        provider = self.get_provider(provider_type)
        return await provider.generate_response(
            messages, temperature, max_tokens
        )

    async def stream_response(
        self,
        messages: List[Dict[str, str]],
        provider_type: Optional[ProviderType] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> AsyncGenerator[str, None]:
        """Stream a response using the specified provider"""
        provider = self.get_provider(provider_type)
        async for chunk in provider.stream_response(
            messages, temperature, max_tokens
        ):
            yield chunk

    async def generate_test_cases(
        self,
        context: str,
        num_questions: int = 5,
        difficulty: str = "medium",
        question_type: str = "multiple_choice",
        provider_type: Optional[ProviderType] = None
    ) -> List[Dict[str, Any]]:
        """Generate test cases from context"""
        provider = self.get_provider(provider_type)
        return await provider.generate_test_cases(
            context, num_questions, difficulty, question_type
        )


# Singleton instance
llm_service = LLMService()
