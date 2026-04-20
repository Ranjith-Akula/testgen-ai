import json
from typing import List, Dict, Any, Optional, AsyncGenerator
from openai import AsyncOpenAI

from .base_provider import BaseProvider


class OpenAIProvider(BaseProvider):
    """OpenAI GPT provider"""

    def __init__(self, api_key: str, model: str = "gpt-4o"):
        super().__init__(api_key, model)
        self.client = AsyncOpenAI(api_key=api_key)

    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.choices[0].message.content

    async def stream_response(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> AsyncGenerator[str, None]:
        stream = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True
        )
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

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

        # Parse JSON response
        try:
            # Extract JSON from response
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
            # Simple validation - in production, make actual API call
            return bool(self.api_key and self.api_key.startswith("sk-"))
        except Exception:
            return False
