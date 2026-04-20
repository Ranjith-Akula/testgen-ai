from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, AsyncGenerator


class BaseProvider(ABC):
    """Base class for all LLM providers"""

    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    @abstractmethod
    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate a response from the LLM"""
        pass

    @abstractmethod
    async def stream_response(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> AsyncGenerator[str, None]:
        """Stream a response from the LLM"""
        pass

    @abstractmethod
    async def generate_test_cases(
        self,
        context: str,
        num_questions: int = 5,
        difficulty: str = "medium",
        question_type: str = "multiple_choice"
    ) -> List[Dict[str, Any]]:
        """Generate test cases from context"""
        pass

    @abstractmethod
    def validate_connection(self) -> bool:
        """Validate the API connection"""
        pass
