from fastapi import APIRouter
from fastapi.responses import JSONResponse

from src.ai.service import list_models

router = APIRouter(tags=["models"])


@router.get("/models")
async def get_models():
    models = await list_models()
    return JSONResponse(content={
        "status": "success",
        "data": models,
    })