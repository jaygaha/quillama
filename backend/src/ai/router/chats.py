from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select, delete
from typing import List
from fastapi.security import HTTPBearer

from src.database import engine
from src.models import ChatSession, Message, User
from src.schemas import ChatList, ChatWithMessages, ChatUpdate
from src.dependencies import get_current_active_user

security = HTTPBearer()

router = APIRouter(prefix="/chats", tags=["chats"], dependencies=[Depends(security)])


@router.get("/", response_model=List[ChatList])
async def list_chats(current_user: User = Depends(get_current_active_user)):
    with Session(engine) as session:
        return session.exec(
            select(ChatSession)
            .where(ChatSession.user_id == current_user.id)
            .order_by(ChatSession.created_at.desc())
        ).all()


@router.get("/{chat_id}/messages", response_model=ChatWithMessages)
def get_chat_with_messages(
    chat_id: int,
    current_user: User = Depends(get_current_active_user)
):
    with Session(engine) as session:
        chat = session.exec(
            select(ChatSession)
            .where(ChatSession.id == chat_id, ChatSession.user_id == current_user.id)
        ).first()

        if not chat:
            raise HTTPException(status_code=404, detail="Chat not found")

        messages = session.exec(
            select(Message)
            .where(Message.chat_session_id == chat_id)
            .order_by(Message.created_at.asc())
        ).all()

        return {"chat": chat, "messages": messages}


@router.patch("/{chat_id}", response_model=ChatList)
def update_chat(
    chat_id: int,
    body: ChatUpdate,
    current_user: User = Depends(get_current_active_user)
):
    with Session(engine) as session:
        chat = session.exec(
            select(ChatSession)
            .where(ChatSession.id == chat_id, ChatSession.user_id == current_user.id)
        ).first()

        if not chat:
            raise HTTPException(status_code=404, detail="Chat not found")

        if body.title is not None:
            chat.title = body.title.strip() or chat.title
        if body.is_pinned is not None:
            chat.is_pinned = body.is_pinned

        session.add(chat)
        session.commit()
        session.refresh(chat)
        return chat


@router.delete("/{chat_id}", status_code=204)
def delete_chat(
    chat_id: int,
    current_user: User = Depends(get_current_active_user)
):
    with Session(engine) as session:
        chat = session.exec(
            select(ChatSession)
            .where(ChatSession.id == chat_id, ChatSession.user_id == current_user.id)
        ).first()

        if not chat:
            raise HTTPException(status_code=404, detail="Chat not found")

        session.exec(delete(Message).where(Message.chat_session_id == chat_id))
        session.delete(chat)
        session.commit()
