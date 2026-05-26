from fastapi import FastAPI
from src.ai.router import model, translate, generate, new_chat, auth, chats, prompt_generator, context_chat
from contextlib import asynccontextmanager
from src.database import create_db_and_tables, run_migrations, seed_database
from src.models import User, ChatSession  # import all to register tables

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Starting up...")
    create_db_and_tables()
    run_migrations()
    seed_database()
    yield
    print("Shutting down...")

app = FastAPI(
    title="Quillama", 
    description="Local ollama dashboard",
    version="0.0.1", 
    lifespan=lifespan
)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(model.router, prefix="/api/v1")
app.include_router(translate.router, prefix="/api/v1")
app.include_router(prompt_generator.router, prefix="/api/v1")
app.include_router(generate.router, prefix="/api/v1")
app.include_router(new_chat.router, prefix="/api/v1")
app.include_router(chats.router, prefix="/api/v1")
app.include_router(context_chat.router, prefix="/api/v1")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5051, reload=True)
