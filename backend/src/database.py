from sqlmodel import SQLModel, create_engine, Session, select

from src.models import User, Model, ModelConfiguration
from src.security import get_password_hash


DB_PATH = "sqlite:///quillama.db"
engine = create_engine(DB_PATH, echo=False, connect_args={"check_same_thread": False})


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def run_migrations():
    from sqlalchemy import text, inspect as sa_inspect

    with engine.connect() as conn:
        cols = [c["name"] for c in sa_inspect(engine).get_columns("chat_sessions")]
        if "context_text" not in cols:
            conn.execute(text("ALTER TABLE chat_sessions ADD COLUMN context_text TEXT"))
        if "context_filename" not in cols:
            conn.execute(text("ALTER TABLE chat_sessions ADD COLUMN context_filename VARCHAR(255)"))
        conn.commit()


def seed_database():
    with Session(engine) as session:
        if session.exec(select(User)).first():
            return

        admin = User(
            username="admin",
            display_name="Administrator",
            email="admin@localhost",
            password_hash=get_password_hash("admin123"),
            role="admin",
            settings={
                "theme": "dark",
                "default_model": "gemma4:e4b",
                "show_token_count": True,
            },
        )
        session.add(admin)
        session.commit()
        print("Admin user created")

        if not session.exec(select(ModelConfiguration)).first():
            first_model = session.exec(select(Model)).first()
            config = ModelConfiguration(
                config_name="Default",
                model_id=first_model.id if first_model else None,
                user_id=admin.id,
                temperature=0.7,
                top_p=0.9,
                top_k=40,
                repeat_penalty=1.1,
                max_tokens=2048,
                num_ctx=2048,
                system_prompt="You are a helpful AI assistant powered by Ollama.",
                stop_sequences=["\nUser:", "\nAssistant:"],
            )
            session.add(config)
            session.commit()
            print("Default model configuration created")