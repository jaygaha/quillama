import io
from typing import Annotated

import pdfplumber
from fastapi import APIRouter, Depends, Header, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer
from sqlmodel import Session

from src.database import engine
from src.models import ChatSession, User
from src.dependencies import get_current_active_user

security = HTTPBearer()

router = APIRouter(prefix="/chats", tags=["context-chat"], dependencies=[Depends(security)])

MAX_BYTES = 500 * 1024  # 500 KB


def _extract_text(file_bytes: bytes, filename: str) -> str:
    if filename.lower().endswith(".pdf"):
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            pages = [page.extract_text() or "" for page in pdf.pages]
        return "\n\n".join(p for p in pages if p.strip())
    return file_bytes.decode("utf-8", errors="replace")


@router.post("/context")
async def create_context_chat(
    file: UploadFile = File(...),
    x_model: Annotated[str, Header()] = "llama3.1",
    current_user: User = Depends(get_current_active_user),
):
    raw = await file.read()

    if len(raw) > MAX_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum allowed size is {MAX_BYTES // 1024} KB.",
        )

    context_text = _extract_text(raw, file.filename or "upload.txt")

    if not context_text.strip():
        raise HTTPException(status_code=422, detail="Could not extract any text from the uploaded file.")

    with Session(engine) as session:
        chat = ChatSession(
            user_id=current_user.id,
            title=file.filename or "Context Chat",
            ollama_model_override=x_model,
            context_text=context_text,
            context_filename=file.filename,
        )
        session.add(chat)
        session.commit()
        session.refresh(chat)

    return JSONResponse(content={
        "status": "success",
        "data": {
            "chat_id": chat.id,
            "title": chat.title,
            "context_filename": chat.context_filename,
            "context_length": len(context_text),
        },
    })
