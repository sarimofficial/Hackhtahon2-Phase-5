"""Chat API routes for AI chatbot."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime
from ..database import get_session
from ..middleware.auth import verify_token, verify_user_access, TokenPayload
from ..middleware.rate_limit import check_rate_limit
from ..services.chat_service import get_chat_service


router = APIRouter(prefix="/api/chat", tags=["chat"])


class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    conversation_id: Optional[str] = Field(
        None,
        description="Optional conversation ID to resume existing conversation"
    )
    message: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="User message (1-500 characters)"
    )


class ChatResponse(BaseModel):
    """Response model for chat endpoint."""
    conversation_id: str = Field(description="Conversation ID (UUID)")
    response: str = Field(description="AI assistant response")
    tool_calls: List[Dict[str, Any]] = Field(
        default=[],
        description="List of tool calls executed during this interaction"
    )


@router.post("/{user_id}", response_model=ChatResponse)
async def chat(
    user_id: str,
    request: ChatRequest,
    token: TokenPayload = Depends(verify_token),
    session: AsyncSession = Depends(get_session),
):
    """
    Send a message to the AI chatbot.
    """
    # Verify user access
    verify_user_access(user_id, token)

    # Check rate limit
    await check_rate_limit(user_id)

    # Validate and parse conversation_id if provided
    conversation_id_uuid: Optional[UUID] = None
    if request.conversation_id:
        try:
            conversation_id_uuid = UUID(request.conversation_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid conversation_id format (must be UUID)"
            )

    # Get chat service
    chat_service = get_chat_service()

    # Process message
    result = await chat_service.process_message(
        session=session,
        user_id=user_id,
        user_email=token.email,
        message=request.message,
        conversation_id=conversation_id_uuid
    )

    # Check for errors in result
    if "error" in result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=result["error"]
        )

    return ChatResponse(
        conversation_id=result["conversation_id"],
        response=result["response"],
        tool_calls=result.get("tool_calls", [])
    )
