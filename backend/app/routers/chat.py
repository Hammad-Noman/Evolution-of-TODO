"""Chat router for conversational AI and agent interactions.

Reference: spec.md Section 4.1 (Chat Endpoint).
Task: T-013 (Agent Loop Logic).
"""

import logging
from uuid import UUID
from typing import List
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_session
from app.dependencies.auth import get_current_user
from app.middleware.rate_limiter import limiter
from app.middleware.sanitization import sanitize_message
from app.models.user import User
from app.models.session import Session as SessionModel
from app.models.message import Message as MessageModel
from app.services.agent_service import call_agent
from app.services.dispatcher import dispatch_tool_calls, extract_tool_calls
from app.services.mcp_tools import OPENAI_TOOL_SCHEMAS
from app.services.session_service import (
    build_conversation_context,
    create_session,
    get_session_history,
    save_message,
)
from app.utils.logger import (
    log_tool_call,
    log_tool_failure,
    log_llm_latency,
    log_parse_error,
    log_sanitization,
    log_chat_message,
)

logger = logging.getLogger(__name__)

router = APIRouter(tags=["chat"])


class ChatRequest(BaseModel):
    """Request schema for chat endpoint."""
    message: str = Field(..., max_length=2000, description="User message to the assistant.")
    session_id: UUID | None = Field(None, description="UUID of the conversation session.")


class ChatResponse(BaseModel):
    """Response schema for chat endpoint."""
    message: str
    session_id: str
    metadata: dict


class SessionCreateResponse(BaseModel):
    """Response schema for session creation."""
    id: str
    user_id: str
    started_at: str
    title: str


class SessionListResponse(BaseModel):
    """Response schema for session list."""
    sessions: List[SessionCreateResponse]


class SessionMessagesResponse(BaseModel):
    """Response schema for session messages."""
    messages: List[dict]


class FeedbackRequest(BaseModel):
    """Request schema for feedback endpoint."""
    message_id: str
    sentiment: str  # 'up' or 'down'


@router.post("", response_model=ChatResponse)
@limiter.limit("20/minute")
async def chat_endpoint(
    request: Request,
    chat_request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    """Chat endpoint with multi-turn agent loop.

    Reference: spec.md Task T-013.
    """
    # 1. Sanitize input
    sanitized_input, stats = sanitize_message(chat_request.message)

    # Log sanitization
    log_sanitization(stats.__dict__, str(current_user.id), str(session_id) if chat_request.session_id else "new")

    # 2. Resolve/Create session
    session_id = chat_request.session_id
    if not session_id:
        new_session = await create_session(current_user.id)
        db.add(new_session)
        await db.commit()
        session_id = new_session.id

    session_id_str = str(session_id)

    # Log user message
    log_chat_message("user", str(current_user.id), session_id_str, len(sanitized_input))

    # 3. Load conversation history
    history = await get_session_history(session_id)

    # 4. Save user message
    user_msg_db = await save_message(
        session_id=session_id,
        user_id=current_user.id,
        role="user",
        content=sanitized_input,
        metadata={"stats": stats.__dict__}
    )
    db.add(user_msg_db)
    await db.commit()

    # 5. Build context for LLM
    # get_session_history already includes system prompt as first element
    # We just need to add the NEW user message to the history for the loop
    messages = history + [{"role": "user", "content": sanitized_input}]

    # 6. Agent Loop (Max 5 iterations to prevent infinite loops)
    final_response = "I'm sorry, I encountered an issue processing your request."
    for i in range(5):
        try:
            # Call LLM
            response = await call_agent(
                messages=messages,
                tools=OPENAI_TOOL_SCHEMAS
            )

            assistant_message = response.choices[0].message
            messages.append(assistant_message.to_dict())

            # Check for tool calls
            tool_calls = extract_tool_calls(response)
            if not tool_calls:
                final_response = assistant_message.content
                break

            # Log and execute tools
            for tool_call in tool_calls:
                log_tool_call(
                    tool_call.function.name,
                    tool_call.function.arguments or {},
                    str(current_user.id),
                    session_id_str
                )

            tool_results = await dispatch_tool_calls(tool_calls, db, current_user.id)
            messages.extend(tool_results)

        except Exception as e:
            logger.error(f"Error in agent loop iteration {i}: {str(e)}")
            log_parse_error(
                sanitized_input,
                type(e).__name__,
                str(current_user.id),
                session_id_str
            )
            raise HTTPException(status_code=500, detail="Error during agent execution.")

    # 7. Save assistant response
    assistant_msg_db = await save_message(
        session_id=session_id,
        user_id=current_user.id,
        role="assistant",
        content=final_response
    )
    db.add(assistant_msg_db)
    await db.commit()

    return {
        "message": final_response,
        "session_id": str(session_id),
        "metadata": {
            "stats": stats.__dict__,
            "user_id": str(current_user.id)
        }
    }


@router.get("/sessions", response_model=SessionListResponse)
async def list_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    """List all chat sessions for the current user.

    Reference: spec.md Section 4.3 (GET /api/chat/sessions)
    """
    result = await db.execute(
        select(SessionModel)
        .where(SessionModel.user_id == current_user.id)
        .order_by(SessionModel.started_at.desc())
    )
    sessions = result.scalars().all()

    return {
        "sessions": [
            {
                "id": str(s.id),
                "user_id": str(s.user_id),
                "started_at": s.started_at.isoformat(),
                "title": s.title,
            }
            for s in sessions
        ]
    }


@router.post("/sessions", response_model=SessionCreateResponse)
async def create_chat_session(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    """Create a new chat session.

    Reference: spec.md Section 4.3 (POST /api/chat/sessions)
    """
    new_session = await create_session(current_user.id)
    db.add(new_session)
    await db.commit()
    await db.refresh(new_session)

    return {
        "id": str(new_session.id),
        "user_id": str(new_session.user_id),
        "started_at": new_session.started_at.isoformat(),
        "title": new_session.title,
    }


@router.get("/sessions/{session_id}/messages", response_model=SessionMessagesResponse)
async def get_session_messages(
    session_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    """Get all messages for a specific chat session.

    Reference: spec.md Section 4.3 (GET /api/chat/sessions/{id}/messages)
    """
    # Verify session exists and belongs to user
    result = await db.execute(
        select(SessionModel).where(
            SessionModel.id == session_id,
            SessionModel.user_id == current_user.id
        )
    )
    session = result.scalar_one_or_none()

    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Get messages
    result = await db.execute(
        select(MessageModel)
        .where(MessageModel.session_id == session_id)
        .order_by(MessageModel.created_at.asc())
    )
    messages = result.scalars().all()

    return {
        "messages": [
            {
                "id": str(m.id),
                "role": m.role,
                "content": m.content,
                "created_at": m.created_at.isoformat(),
                "metadata": m.metadata or {},
            }
            for m in messages
        ]
    }


@router.post("/feedback")
async def submit_feedback(
    feedback_request: FeedbackRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_session),
):
    """Submit feedback for an assistant message.

    Reference: spec.md Section 4.3 (POST /api/chat/feedback)
    """
    # Validate sentiment
    if feedback_request.sentiment not in ('up', 'down'):
        raise HTTPException(status_code=400, detail="Invalid sentiment. Must be 'up' or 'down'")

    # Verify message exists and belongs to user
    result = await db.execute(
        select(MessageModel).where(
            MessageModel.id == UUID(feedback_request.message_id),
            MessageModel.user_id == current_user.id
        )
    )
    message = result.scalar_one_or_none()

    if not message:
        raise HTTPException(status_code=404, detail="Message not found")

    # Append feedback to message metadata
    feedback_data = message.metadata.get("user_feedback", []) if message.metadata else []
    feedback_data.append({
        "sentiment": feedback_request.sentiment,
        "timestamp": datetime.now().isoformat()
    })

    if message.metadata:
        message.metadata["user_feedback"] = feedback_data
    else:
        message.metadata = {"user_feedback": feedback_data}

    await db.commit()

    return {"success": True}
