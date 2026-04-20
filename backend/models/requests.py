from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class ProviderEnum(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    COHERE = "cohere"


class DifficultyEnum(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class QuestionTypeEnum(str, Enum):
    MULTIPLE_CHOICE = "multiple_choice"
    TRUE_FALSE = "true_false"
    SHORT_ANSWER = "short_answer"
    FILL_IN_BLANK = "fill_in_blank"


# Request Models

class UploadDocumentRequest(BaseModel):
    file: bytes


class ChatRequestModel(BaseModel):
    message: str = Field(..., min_length=1)
    history: List[Dict[str, str]] = []
    provider: Optional[ProviderEnum] = None
    use_rag: bool = True
    temperature: float = Field(default=0.7, ge=0, le=2)


class GenerateTestCasesRequest(BaseModel):
    query: str = Field(..., min_length=1)
    num_questions: int = Field(default=5, ge=1, le=50)
    difficulty: DifficultyEnum = DifficultyEnum.MEDIUM
    question_type: QuestionTypeEnum = QuestionTypeEnum.MULTIPLE_CHOICE
    provider: Optional[ProviderEnum] = None


class ExportRequestModel(BaseModel):
    test_cases: List[Dict[str, Any]]
    format: str = Field(default="json")
    title: Optional[str] = None


# Response Models

class UploadResponse(BaseModel):
    message: str
    filename: str
    chunks_added: int


class DocumentInfo(BaseModel):
    source: str
    chunk_count: int
    added_at: str


class ListDocumentsResponse(BaseModel):
    documents: List[DocumentInfo]


class ChatResponseModel(BaseModel):
    response: str
    context_used: bool
    provider: str


class TestCaseModel(BaseModel):
    question: str
    options: Optional[List[str]] = None
    correct_answer: Any
    explanation: Optional[str] = None
    difficulty: str
    type: str


class TestCaseSummary(BaseModel):
    total: int
    by_difficulty: Dict[str, int]
    by_type: Dict[str, int]
    has_explanations: int


class GenerateTestCasesResponse(BaseModel):
    test_cases: List[TestCaseModel]
    summary: TestCaseSummary
    context_chunks: int


class ExportResponse(BaseModel):
    success: bool
    download_url: Optional[str] = None
    data: Optional[Dict[str, Any]] = None


class ProviderInfo(BaseModel):
    name: str
    configured: bool


class ListProvidersResponse(BaseModel):
    providers: List[ProviderInfo]


class HealthResponse(BaseModel):
    status: str
    version: str = "1.0.0"
