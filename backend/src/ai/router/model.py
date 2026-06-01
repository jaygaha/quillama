import json
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.security import HTTPBearer
from pydantic import BaseModel

from src.ai.service import list_models, show_model, pull_model_stream, delete_model
from src.dependencies import get_current_active_user

security = HTTPBearer()

router = APIRouter(tags=["models"], dependencies=[Depends(security)])


class ModelNameRequest(BaseModel):
    model: str


# ── List installed models (all authenticated users) ─────────────────────────
@router.get("/models")
async def get_models(_user=Depends(get_current_active_user)):
    models = await list_models()
    return JSONResponse(content={
        "status": "success",
        "data": models,
    })


# ── Show model details ───────────────────────────────────────────────────────
@router.post("/models/show")
async def get_model_show(body: ModelNameRequest, _user=Depends(get_current_active_user)):
    info = await show_model(body.model)
    return JSONResponse(content={
        "status": "success",
        "data": info,
    })


# ── Pull a model (SSE streaming progress) ───────────────────────────────────
@router.post("/models/pull")
async def pull_model(body: ModelNameRequest, _user=Depends(get_current_active_user)):
    """
    Proxies the Ollama pull NDJSON stream as Server-Sent Events.
    Each event: data: { status, completed, total } \\n\\n
    """
    async def event_generator():
        try:
            async for line in pull_model_stream(body.model):
                yield f"data: {line}\n\n"
        except Exception as e:
            error_payload = json.dumps({"status": "error", "message": str(e)})
            yield f"data: {error_payload}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


# ── Delete a model ───────────────────────────────────────────────────────────
@router.delete("/models")
async def remove_model(body: ModelNameRequest, _user=Depends(get_current_active_user)):
    result = await delete_model(body.model)
    return JSONResponse(content={
        "status": "success",
        "data": result,
    })