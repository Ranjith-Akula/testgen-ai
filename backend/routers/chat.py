from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Dict, Optional, AsyncGenerator
import json

from services.rag_service import rag_service
from services.llm_service import llm_service, ProviderType
from services.testcase_builder import testcase_builder

router = APIRouter()


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    history: List[ChatMessage] = []
    provider: Optional[str] = None
    use_rag: bool = True
    temperature: float = 0.7


class TestCaseGenerationRequest(BaseModel):
    query: str
    num_questions: int = 5
    difficulty: str = "medium"
    question_type: str = "multiple_choice"
    provider: Optional[str] = None


@router.post("/chat")
async def chat(request: ChatRequest):
    """Chat with the LLM, optionally using RAG"""
    try:
        # Get context from RAG if enabled
        context = ""
        if request.use_rag:
            context = await rag_service.get_context(request.message)

        # Build messages
        messages = []

        if context:
            system_prompt = f"""You are a helpful assistant. Use the following context from uploaded documents to answer questions.

Context:
{context}

If the context doesn't contain relevant information, say so honestly."""
            messages.append({"role": "system", "content": system_prompt})

        # Add history
        for msg in request.history:
            messages.append({"role": msg.role, "content": msg.content})

        # Add current message
        messages.append({"role": "user", "content": request.message})

        # Get provider
        provider_type = None
        if request.provider:
            try:
                provider_type = ProviderType(request.provider)
            except ValueError:
                pass

        # Generate response
        response = await llm_service.generate_response(
            messages,
            provider_type=provider_type,
            temperature=request.temperature
        )

        return {
            "response": response,
            "context_used": bool(context),
            "provider": request.provider or "default"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """Stream chat response"""
    try:
        context = ""
        if request.use_rag:
            context = await rag_service.get_context(request.message)

        messages = []
        if context:
            system_prompt = f"""You are a helpful assistant. Use the following context from uploaded documents to answer questions.

Context:
{context}"""
            messages.append({"role": "system", "content": system_prompt})

        for msg in request.history:
            messages.append({"role": msg.role, "content": msg.content})

        messages.append({"role": "user", "content": request.message})

        provider_type = None
        if request.provider:
            try:
                provider_type = ProviderType(request.provider)
            except ValueError:
                pass

        async def generate() -> AsyncGenerator[str, None]:
            async for chunk in llm_service.stream_response(
                messages,
                provider_type=provider_type,
                temperature=request.temperature
            ):
                yield json.dumps({"chunk": chunk}) + "\n"

        return StreamingResponse(
            generate(),
            media_type="application/x-ndjson"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-test-cases")
async def generate_test_cases(request: TestCaseGenerationRequest):
    """Generate test cases from context"""
    try:
        # Get context from RAG
        context = await rag_service.get_context(request.query)

        if not context:
            raise HTTPException(
                status_code=400,
                detail="No relevant context found. Please upload documents first."
            )

        # Get provider
        provider_type = None
        if request.provider:
            try:
                provider_type = ProviderType(request.provider)
            except ValueError:
                pass

        # Generate test cases
        test_cases = await llm_service.generate_test_cases(
            context=context,
            num_questions=request.num_questions,
            difficulty=request.difficulty,
            question_type=request.question_type,
            provider_type=provider_type
        )

        # Add metadata
        for tc in test_cases:
            tc["difficulty"] = request.difficulty
            tc["type"] = request.question_type

        # Validate and shuffle options
        for tc in test_cases:
            testcase_builder.shuffle_options(tc)

        summary = testcase_builder.generate_summary(test_cases)

        return {
            "test_cases": test_cases,
            "summary": summary,
            "context_chunks": len(context.split("\n\n"))
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/providers")
async def list_providers():
    """List available LLM providers"""
    return {
        "providers": llm_service.list_available_providers()
    }
