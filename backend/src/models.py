from datetime import datetime, timezone
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import JSON, Column, Text, CheckConstraint, String

# Non-table base — subclasses opt-in with table=True
class Base(SQLModel):
    id: Optional[int] = Field(default=None, primary_key=True, index=True)
    created_at: Optional[datetime] = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: Optional[datetime] = Field(default_factory=lambda: datetime.now(timezone.utc))

class User(Base, table=True):
    __tablename__ = "users"

    username: str = Field(unique=True, index=True, max_length=50)
    display_name: Optional[str] = Field(default=None, max_length=100)
    email: Optional[str] = Field(default=None, unique=True, max_length=255)
    password_hash: Optional[str] = Field(default=None)
    role: str = Field(
        default="user",
        sa_column=Column(String, CheckConstraint("role IN ('admin', 'user')"), default="user"),
    )
    avatar_url: Optional[str] = None
    settings: dict = Field(default_factory=dict, sa_column=Column(JSON))
    is_active: bool = Field(default=True)

    # Relationships
    chat_sessions: List["ChatSession"] = Relationship(back_populates="user")

# Ollama models
class Model(Base, table=True):
    __tablename__ = "models"

    ollama_model_name: str = Field(unique=True, index=True, max_length=100)
    display_name: str = Field(max_length=100)
    model_family: Optional[str] = Field(default=None, max_length=50)
    parameter_size: Optional[str] = Field(default=None, max_length=20)
    quantization: Optional[str] = Field(default=None, max_length=20)
    context_length: int = Field(default=8192)
    is_vision_capable: bool = Field(default=False)
    last_pulled_at: Optional[datetime] = None    

# Model configurations
class ModelConfiguration(Base, table=True):
    __tablename__ = "model_configurations"

    config_name: str = Field(max_length=100)
    model_id: Optional[int] = Field(default=None, foreign_key="models.id")
    user_id: Optional[int] = Field(default=None, foreign_key="users.id")  # NULL = global preset
    temperature: float = Field(default=0.8)
    top_p: float = Field(default=0.9)
    top_k: int = Field(default=40)
    repeat_penalty: float = Field(default=1.1)
    max_tokens: Optional[int] = None
    num_ctx: int = Field(default=2048)
    system_prompt: Optional[str] = Field(default=None, sa_column=Column(Text))
    stop_sequences: Optional[list] = Field(default=None, sa_column=Column(JSON))
    is_public: bool = Field(default=True)

    # Relationships
    model: Model = Relationship()
    user: Optional[User] = Relationship()

# Chat sessions
class ChatSession(Base, table=True):
    __tablename__ = "chat_sessions"

    user_id: int = Field(foreign_key="users.id")
    title: str = Field(default="New Chat", max_length=200)
    model_config_id: Optional[int] = Field(default=None, foreign_key="model_configurations.id")
    ollama_model_override: Optional[str] = Field(default=None, max_length=100)
    is_pinned: bool = Field(default=False)
    is_archived: bool = Field(default=False)
    tags: Optional[list] = Field(default=None, sa_column=Column(JSON))
    extra_metadata: dict = Field(default_factory=dict, sa_column=Column(JSON))
    last_message_at: Optional[datetime] = None
    context_text: Optional[str] = Field(default=None, sa_column=Column(Text))
    context_filename: Optional[str] = Field(default=None, max_length=255)

    user: User = Relationship(back_populates="chat_sessions")
    messages: List["Message"] = Relationship(back_populates="chat_session")

# Messages
class Message(Base, table=True):
    __tablename__ = "messages"

    chat_session_id: int = Field(foreign_key="chat_sessions.id")
    role: str = Field(max_length=20)
    content: str = Field(sa_column=Column(Text))
    token_count: Optional[int] = None
    extra_metadata: dict = Field(default_factory=dict, sa_column=Column(JSON))
    parent_message_id: Optional[int] = Field(foreign_key="messages.id", nullable=True)

    chat_session: ChatSession = Relationship(back_populates="messages")
    parent_message: Optional["Message"] = Relationship(sa_relationship_kwargs={"remote_side": "Message.id"})