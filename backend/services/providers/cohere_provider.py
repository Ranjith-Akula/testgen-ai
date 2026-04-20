import json
from typing import List, Dict, Any, Optional, AsyncGenerator
import cohere

from .base_provider import BaseProvider


class CohereProvider(BaseProvider):
    """Cohere provider"""

    def __init__(self, api_key: str, model: str = "command-r-plus"):
        super().__init__(api_key, model)
        self.client = cohere.AsyncClient(api_key=api_key)

    async def generate_response(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        # Convert messages to Cohere chat format
        chat_history = []
        message = ""

        for msg in messages:
            if msg["role"] == "system":
                chat_history.append({
                    "role": "SYSTEM",
                    "message": msg["content"]
                })
            elif msg["role"] == "assistant":
                chat_history.append({
                    "role": "CHATBOT",
                    "message": msg["content"]
                })
            else:
                message = msg["content"]

        response = await self.client.chat(
            model=self.model,
            message=message,
            chat_history=chat_history if chat_history else None,
            temperature=temperature,
            max_tokens=max_tokens
        )
        return response.text

    async def stream_response(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> AsyncGenerator[str, None]:
        chat_history = []
        message = ""

        for msg in messages:
            if msg["role"] == "system":
                chat_history.append({
                    "role": "SYSTEM",
                    "message": msg["content"]
                })
            elif msg["role"] == "assistant":
                chat_history.append({
                    "role": "CHATBOT",
                    "message": msg["content"]
                })
            else:
                message = msg["content"]

        stream = await self.client.chat_stream(
            model=self.model,
            message=message,
            chat_history=chat_history if chat_history else None,
            temperature=temperature,
            max_tokens=max_tokens
        )

        async for event in stream:
            if event.event_type == "text-generation":
                yield event.text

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
            return bool(self.api_key and len(self.api_key) > 20)
        except Exception:
            return False
