from typing import Annotated

from fastapi import APIRouter, Header
from fastapi.responses import JSONResponse

from src.ai.service import generate_prompt_text
from src.ai.model import PromptGenerateRequest
from src.ai.constants import DEFAULT_MODEL

router = APIRouter(tags=["prompt-generator"])


@router.post("/generate-prompt")
async def generate_prompt(
    request: PromptGenerateRequest,
    x_model: Annotated[str, Header()] = DEFAULT_MODEL,
):
    response = await generate_prompt_text(x_model, request.prompt, request.prompt_type)
    return JSONResponse(content={
        "status": "success",
        "data": response,
        "metadata": {
            "model": x_model,
            "prompt_type": request.prompt_type,
        },
    })