from typing import Annotated

from fastapi import APIRouter, Header
from fastapi.responses import JSONResponse

from src.ai.service import translate_text, rewrite_summarize_text
from src.ai.model import TranslateRequest, RewriteSummarizeRequest
from src.ai.constants import DEFAULT_MODEL

router = APIRouter(tags=["translate"])


@router.post("/translate")
async def translate(
    request: TranslateRequest,
    x_model: Annotated[str, Header()] = DEFAULT_MODEL,
):
    response = await translate_text(
        x_model, request.source_text, request.source_language, request.target_language
    )
    return JSONResponse(content={
        "status": "success",
        "data": response,
        "metadata": {
            "model": x_model,
            "source_language": request.source_language,
            "target_language": request.target_language,
        },
    })


@router.post("/rewrite")
async def rewrite(
    request: RewriteSummarizeRequest,
    x_model: Annotated[str, Header()] = DEFAULT_MODEL,
):
    response = await rewrite_summarize_text(
        x_model, request.source_text, request.source_language, request.tone, task="rewrite"
    )
    return JSONResponse(content={
        "status": "success",
        "data": response,
        "metadata": {
            "model": x_model,
            "source_language": request.source_language,
        },
    })


@router.post("/summarize")
async def summarize(
    request: RewriteSummarizeRequest,
    x_model: Annotated[str, Header()] = DEFAULT_MODEL,
):
    response = await rewrite_summarize_text(
        x_model, request.source_text, request.source_language, task="summarize"
    )
    return JSONResponse(content={
        "status": "success",
        "data": response,
        "metadata": {
            "model": x_model,
            "source_language": request.source_language,
        },
    })
