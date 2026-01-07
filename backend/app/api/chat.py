from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from typing import AsyncGenerator
import json

from ..schemas.chat import ChatRequest, ChatResponse
from ..services.llm_service import LLMService
from ..services.rag_service import RAGService

router = APIRouter()
llm_service = LLMService()
rag_service = RAGService()


@router.post("/stream")
async def chat_stream(request: ChatRequest) -> StreamingResponse:
    """
    Streaming chat endpoint with RAG
    """
    try:
        # Get relevant context from documents
        context = await rag_service.retrieve_context(request.message)

        # Stream the response
        async def generate_response() -> AsyncGenerator[str, None]:
            async for chunk in llm_service.stream_chat(
                message=request.message,
                context=context,
                conversation_history=request.conversation_history
            ):
                # Yield SSE formatted data
                yield f"data: {json.dumps({'chunk': chunk})}\n\n"

            # Send end signal
            yield "data: [DONE]\n\n"

        return StreamingResponse(
            generate_response(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            }
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/")
async def chat(request: ChatRequest) -> ChatResponse:
    """
    Non-streaming chat endpoint with RAG
    """
    try:
        # Get relevant context from documents
        context = await rag_service.retrieve_context(request.message)

        # Get complete response
        response = await llm_service.chat(
            message=request.message,
            context=context,
            conversation_history=request.conversation_history
        )

        return ChatResponse(response=response)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
