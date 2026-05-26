import json
import ollama
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from fastapi.security import HTTPBearer
from sqlmodel import Session
from typing import AsyncGenerator

from src.database import engine
from src.models import ChatSession, Message, User, ModelConfiguration
from src.schemas import NewChatGenerateRequest
from src.dependencies import get_current_active_user

security = HTTPBearer()

router = APIRouter(prefix="/chats", tags=["chats"], dependencies=[Depends(security)])


async def _stream(request: NewChatGenerateRequest, user: User) -> AsyncGenerator[str, None]:
    with Session(engine) as session:
        chat = ChatSession(
            user_id=user.id,
            title=request.title or "New Chat",
            ollama_model_override=request.model_override,
            model_config_id=request.model_config_id,
        )
        session.add(chat)
        session.commit()
        session.refresh(chat)

        yield f"data: {json.dumps({'type': 'chat_created', 'chat_id': chat.id, 'title': chat.title, 'done': False})}\n\n"

        user_msg = Message(chat_session_id=chat.id, role="user", content=request.message)
        session.add(user_msg)
        session.commit()

        model_name = request.model_override
        if not model_name:
            config = session.get(ModelConfiguration, request.model_config_id) if request.model_config_id else None
            model_name = config.model.ollama_model_name if config and config.model else "llama3.1"

        full_response = ""
        try:
            stream = ollama.chat(
                model=model_name,
                messages=[{"role": "user", "content": request.message}],
                stream=True,
                options={"temperature": request.temperature, "num_predict": request.max_tokens},
            )

            for chunk in stream:
                delta = chunk.get("message", {}).get("content", "")
                if delta:
                    full_response += delta
                    yield f"data: {json.dumps({'role': 'assistant', 'content': delta, 'done': False})}\n\n"

            assistant_msg = Message(
                chat_session_id=chat.id,
                role="assistant",
                content=full_response,
                token_count=len(full_response.split()),
            )
            session.add(assistant_msg)
            chat.last_message_at = assistant_msg.created_at

            # Generate a relevant title from the first message
            try:
                title_prompt = (
                    f"Generate a short title (3-6 words) for a conversation that starts with:\n"
                    f"\"{request.message}\"\n"
                    f"Reply with only the title, no quotes, no punctuation at the end."
                )
                title_resp = ollama.chat(
                    model=model_name,
                    messages=[{"role": "user", "content": title_prompt}],
                    stream=False,
                )
                generated = title_resp.get("message", {}).get("content", "").strip().strip('"').strip("'")
                if generated:
                    chat.title = generated[:200]
            except Exception:
                pass  # keep default title on failure

            session.add(chat)
            session.commit()

            yield f"data: {json.dumps({'type': 'title_updated', 'title': chat.title, 'done': False})}\n\n"
            yield f"data: {json.dumps({'role': 'assistant', 'content': '', 'done': True})}\n\n"

        except Exception as e:
            yield f"data: {json.dumps({'error': str(e), 'done': True})}\n\n"


@router.post("/generate", response_class=StreamingResponse)
async def create_and_generate(
    request: NewChatGenerateRequest,
    current_user: User = Depends(get_current_active_user),
):
    return StreamingResponse(_stream(request, current_user), media_type="text/event-stream")
