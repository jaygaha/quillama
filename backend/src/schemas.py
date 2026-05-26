"""
The response schemas for the API.
"""

from pydantic import BaseModel, ConfigDict, Field, EmailStr
from datetime import datetime
from typing import Optional, List, Dict, Any

# Auth
class UserRegister(BaseModel):
    username: str
    password: str
    display_name: Optional[str] = None
    email: Optional[EmailStr] = None

class UserLogin(BaseModel):
    username: str
    password: str

class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    display_name: Optional[str]
    role: str
    avatar_url: Optional[str]
    created_at: datetime

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Optional[UserRead] = None

class Logout(BaseModel):
    message: str
    status: str = "success"
    

class ChatSessionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    model_config_id: Optional[int]
    created_at: datetime
    last_message_at: Optional[datetime]
    is_pinned: bool
    context_filename: Optional[str] = None
    has_context: bool = False

    @classmethod
    def model_validate(cls, obj, **kwargs):
        instance = super().model_validate(obj, **kwargs)
        if hasattr(obj, 'context_text'):
            instance.has_context = bool(obj.context_text)
        return instance

class ChatUpdate(BaseModel):
    title: Optional[str] = None
    is_pinned: Optional[bool] = None

class ChatGenerateRequest(BaseModel):
    message: str
    model_override: Optional[str] = None          # e.g. "llama3.1"
    model_config_id: Optional[int] = None
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = None

class ChatStreamResponse(BaseModel):
    id: int
    role: str
    content: str
    done: bool = False

class NewChatGenerateRequest(BaseModel):
    title: Optional[str] = None
    message: str
    model_override: Optional[str] = None
    model_config_id: Optional[int] = None
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = None

class ChatList(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    created_at: datetime
    last_message_at: Optional[datetime]
    is_pinned: bool
    context_filename: Optional[str] = None


class MessageCreate(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    metadata: Optional[Dict[str, Any]] = None
    parent_message_id: Optional[int] = None

class MessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    content: str
    created_at: datetime
    token_count: Optional[int]
    extra_metadata: Dict[str, Any] = {}

class ChatWithMessages(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    chat: ChatSessionRead
    messages: List[MessageRead]
