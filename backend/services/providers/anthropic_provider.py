import json
from typing import List, Dict, Any, Optional, AsyncGenerator
import anthropic

from .base_provider import BaseProvider


class AnthropicProvider(BaseProvider):
    """Anthropic Claude provider"""

    def __init__(self, api_key: str, model: str = "claude-3-5-sonnet-20241022"):
        super().__init__(api_key, model)
        self.client = anthropic.AsyncClient(api_key=api_key)

    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        # Convert messages to Anthropic format
        system_message = ""
        anthropic_messages = []

        for msg in messages:
            if msg["role"] == "system":
                system_message = msg["content"]
            else:
                anthropic_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })

        response = await self.client.messages.create(
            model=self.model,
            max_tokens=max_tokens or 4096,
            system=system_message,
            messages=anthropic_messages,
            temperature=temperature
        )
        return response.content[0].text

    async def stream_response(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> AsyncGenerator[str, None]:
        system_message = ""
        anthropic_messages = []

        for msg in messages:
            if msg["role"] == "system":
                system_message = msg["content"]
            else:
                anthropic_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })

        async with self.client.messages.stream(
            model=self.model,
            max_tokens=max_tokens or 4096,
            system=system_message,
            messages=anthropic_messages,
            temperature=temperature
        ) as stream:
            async for text in stream.text_stream:
                yield text

    async def generate_test_cases(
        self,
        context: str,
        num_questions: int = 5,
        difficulty: str = "medium",
        question_type: str = "multiple_choice"
    ) -> List[Dict[str, Any]]:
        prompt = self._build_test_case_prompt(
            context, num_questions, difficulty, question_type
        )
        messages = [{"role": "user", "content": prompt}]
        response = await self.generate_response(messages, temperature=0.7)

        try:
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                json_str = response[start:end]
                data = json.loads(json_str)
                return data.get("questions", [])
        except json.JSONDecodeError:
            pass

        return []

    def _build_test_case_prompt(
        self,
        context: str,
        num_questions: int,
        difficulty: str,
        question_type: str
    ) -> str:
        return f"""Based on the following context, generate {num_questions} {difficulty} difficulty {question_type} questions.
Return ONLY a valid JSON object with a "questions" array. Each question should have:
- "question": the question text
- "options": array of 4 options (for multiple_choice)
- "correct_answer": the correct answer (index for multiple_choice, text otherwise)
- "explanation": brief explanation

Context:
{context}

Response format:
{{
  "questions": [
    {{
      "question": "...",
      "options": ["A", "B", "C", "D"],
      "correct_answer": 0,
      "explanation": "..."
    }}
  ]
}}"""

    def validate_connection(self) -> bool:
        try:
            return bool(self.api_key and self.api_key.startswith("sk-ant-"))
        except Exception:
            return False
