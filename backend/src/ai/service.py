import traceback

import httpx
from fastapi import HTTPException

from .constants import (
    OLLAMA_CHAT_URL,
    OLLAMA_TAGS_URL,
    OLLAMA_SHOW_URL,
    OLLAMA_PULL_URL,
    OLLAMA_DELETE_URL,
    PROMPT_TEMPLATE,
    PROMPT_GENERATOR_TYPE_SIMPLE,
    PROMPT_GENERATOR_TYPE_ADVANCED,
    PROMPT_GENERATOR_TYPE_EXPERT,
    PROMPT_TEMPLATE_GENERATOR_TYPES,
)

# Shared base system prompt for all language tasks
_BASE_SYSTEM_LANGUAGE = (
    "You are a precise, reliable, and professional language assistant. "
    "Always follow instructions exactly and output only what is requested."
)

_BASE_SYSTEM_PROMPT_ENGINEER = (
    "You are an expert professional prompt engineer.\n\n"
    "Generates the appropriate prompt string.\n"
    ":param prompt: The main subject matter.\n"
    ":param complexity: Must be one of 'simple', 'advanced', or 'expert'."
)


def _ollama_error(e: Exception) -> HTTPException:
    """Convert a caught exception into a structured 500 HTTPException."""
    traceback.print_exc()
    return HTTPException(
        status_code=500,
        detail={
            "status": "error",
            "message": str(e),
            "error": traceback.format_exc(),
        },
    )


async def list_models():
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(OLLAMA_TAGS_URL)
            response.raise_for_status()
            return response.json()["models"]
    except Exception as e:
        raise _ollama_error(e)


async def show_model(name: str):
    """Return detailed info for a single Ollama model."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(OLLAMA_SHOW_URL, json={"model": name}, timeout=30.0)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        raise _ollama_error(e)


async def pull_model_stream(name: str):
    """Async generator that yields raw NDJSON lines from the Ollama pull stream."""
    try:
        async with httpx.AsyncClient(timeout=None) as client:
            async with client.stream(
                "POST", OLLAMA_PULL_URL, json={"model": name, "stream": True}
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.strip():
                        yield line
    except Exception as e:
        raise _ollama_error(e)


async def delete_model(name: str):
    """Delete a local Ollama model."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.request(
                "DELETE", OLLAMA_DELETE_URL, json={"model": name}, timeout=30.0
            )
            response.raise_for_status()
            return {"deleted": name}
    except Exception as e:
        raise _ollama_error(e)


async def translate_text(model: str, source_text: str, source_language: str, target_language: str):
    system_prompt = (
        f"{_BASE_SYSTEM_LANGUAGE}\n\n"
        + PROMPT_TEMPLATE["TRANSLATE"].format(
            target_language=target_language,
            source_language=source_language,
        )
    )
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": source_text},
        ],
        "stream": False,
        "think": False,
    }
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(OLLAMA_CHAT_URL, json=payload, timeout=120.0)
            response.raise_for_status()
            return response.json()["message"]["content"]
    except Exception as e:
        raise _ollama_error(e)


async def rewrite_summarize_text(
    model: str,
    source_text: str,
    source_language: str,
    tone: str | None = None,
    task: str = "rewrite",
):
    task_key = "summarize" if task == "summarize" else "rewrite"
    system_prompt = (
        f"{_BASE_SYSTEM_LANGUAGE}\n\n"
        + PROMPT_TEMPLATE[task_key.upper()].format(
            source_language=source_language,
            tone=tone or "neutral",
        )
    )
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": source_text},
        ],
        "stream": False,
        "think": False,
    }
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(OLLAMA_CHAT_URL, json=payload, timeout=120.0)
            response.raise_for_status()
            return response.json()["message"]["content"]
    except Exception as e:
        raise _ollama_error(e)


async def generate_prompt_text(model: str, prompt: str, prompt_type: str):
    prompt_type_key = prompt_type.lower()
    if prompt_type_key not in PROMPT_TEMPLATE_GENERATOR_TYPES:
        prompt_type_key = PROMPT_GENERATOR_TYPE_SIMPLE

    think = prompt_type_key in {PROMPT_GENERATOR_TYPE_ADVANCED, PROMPT_GENERATOR_TYPE_EXPERT}
    system_prompt = (
        f"{_BASE_SYSTEM_PROMPT_ENGINEER}\n\n"
        + PROMPT_TEMPLATE_GENERATOR_TYPES[prompt_type_key].format(
            prompt=prompt,
            complexity=prompt_type_key,
        )
    )
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        "stream": False,
        "think": think,
    }
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(OLLAMA_CHAT_URL, json=payload, timeout=120.0)
            response.raise_for_status()
            return response.json()["message"]["content"]
    except Exception as e:
        raise _ollama_error(e)