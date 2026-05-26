import json
import ollama
from sqlmodel import Session, select
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from typing import AsyncGenerator
from fastapi.security import HTTPBearer

from src.database import engine
from src.models import ChatSession, Message, User, ModelConfiguration
from src.schemas import ChatGenerateRequest, ChatStreamResponse
from src.dependencies import get_current_active_user

security = HTTPBearer()

router = APIRouter(prefix="/chats", tags=["generate"], dependencies=[Depends(security)])

async def stream_response(
    chat_id: int,
    user_message: str,
    model_name: str,
    options: dict,
    current_user: User
) -> AsyncGenerator[str, None]:
    """Core streaming logic"""
    with Session(engine) as session:
        # Load chat early to access context
        chat = session.get(ChatSession, chat_id)

        # Save user message to the DB
        user_msg = Message(
            chat_session_id=chat_id,
            role="user",
            content=user_message
        )
        session.add(user_msg)
        session.commit()
        session.refresh(user_msg)

        yield f"data: {json.dumps({'id': str(user_msg.id), 'role': 'user', 'content': user_message, 'done': False})}\n\n"

        # Build conversation history
        messages = session.exec(
            select(Message)
            .where(Message.chat_session_id == chat_id)
            .order_by(Message.created_at.asc())
        ).all()

        # Prepend context as system message when the chat has uploaded context
        context_messages = []
        if chat and chat.context_text:
            context_messages = [{
                "role": "system",
                "content": (
                    "You are a helpful assistant. Answer questions using the following "
                    "document as your primary source:\n\n" + chat.context_text
                ),
            }]

        history = context_messages + [
            {"role": m.role, "content": m.content}
            for m in messages
        ]

        # Stream from Ollama
        full_response = ""
        last_chunk = None
        try:
            stream = ollama.chat(
                model=model_name,
                messages=history,
                stream=True,
                options=options
            )

            for chunk in stream:
                delta = chunk.get("message", {}).get("content", "")
                if delta:
                    full_response += delta
                    yield f"data: {json.dumps({
                        'id': None,
                        'role': 'assistant',
                        'content': delta,
                        'done': False
                    })}\n\n"

            # Save final Assistant message
            assistant_msg = Message(
                chat_session_id=chat_id,
                role="assistant",
                content=full_response,
                token_count=len(full_response.split())  # rough estimate
            )
            session.add(assistant_msg)

            # Update chat timestamp
            if chat:
                chat.last_message_at = assistant_msg.created_at
                session.add(chat)

            session.commit()
            session.refresh(assistant_msg)

            # Final done signal
            yield f"data: {ChatStreamResponse(
                id=assistant_msg.id,
                role='assistant',
                content=assistant_msg.content,
                done=True
            ).model_dump_json()}\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'error': str(e), 'done': True})}\n\n"


@router.post("/{chat_id}/generate", response_class=StreamingResponse)
async def generate_stream(
    chat_id: int,
    request: ChatGenerateRequest,
    current_user: User = Depends(get_current_active_user)
):
    with Session(engine) as session:
        # Verify chat ownership
        chat = session.exec(
            select(ChatSession)
            .where(ChatSession.id == chat_id, ChatSession.user_id == current_user.id)
        ).first()

        if not chat:
            raise HTTPException(status_code=404, detail="Chat session not found")

        # Determine model
        model_name = request.model_override or chat.ollama_model_override
        if not model_name:
            # Fallback to default config or first model
            config = session.get(ModelConfiguration, request.model_config_id) if request.model_config_id else None
            model_name = config.model.ollama_model_name if config and config.model else "llama3.1"

        options = {
            "temperature": request.temperature,
            "num_predict": request.max_tokens,
        }

    return StreamingResponse(
        stream_response(chat_id, request.message, model_name, options, current_user),
        media_type="text/event-stream"
    )
    