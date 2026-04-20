from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class Message(BaseModel):
    role: str = Field(..., pattern="^(user|assistant|system)$")
    content: str


class SearchResult(BaseModel):
    content: str
    metadata: Dict[str, Any]
    distance: float


class TestCase(BaseModel):
    id: Optional[int] = None
    question: str
    options: Optional[List[str]] = None
    correct_answer: Any
    explanation: Optional[str] = None
    difficulty: str = "medium"
    type: str = "multiple_choice"


class QuizFormat(BaseModel):
    title: str
    questions: List[TestCase]
    total_questions: int


class ExportData(BaseModel):
    test_cases: List[TestCase]
    count: int


class StreamChunk(BaseModel):
    chunk: str


class ErrorResponse(BaseModel):
    detail: str
    status_code: int = 500


class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int = 1
    page_size: int = 10
