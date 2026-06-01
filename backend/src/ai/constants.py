from types import MappingProxyType

OLLAMA_URL = "http://localhost:11434"
DEFAULT_MODEL = "gemma4:e4b"

OLLAMA_CHAT_URL   = f"{OLLAMA_URL}/api/chat"
OLLAMA_TAGS_URL   = f"{OLLAMA_URL}/api/tags"
OLLAMA_SHOW_URL   = f"{OLLAMA_URL}/api/show"
OLLAMA_PULL_URL   = f"{OLLAMA_URL}/api/pull"
OLLAMA_DELETE_URL = f"{OLLAMA_URL}/api/delete"

PROMPT_TEMPLATE = MappingProxyType({
    "TRANSLATE": (
        "You are an expert professional translator. "
        "Translate the following text from {source_language} to {target_language}. "
        "Preserve the original meaning, tone, and style as much as possible. "
        "If the text is already in {target_language}, return it unchanged. "
        "\n\n"
        "Output ONLY the translation. "
        "Do not add any explanations, notes, greetings, or extra text."
    ),

    "REWRITE": (
        "You are an expert professional editor and rewriter. "
        "Rewrite the following text in {source_language}. "
        "Make it more concise, clear, and natural while preserving the original meaning. "
        "Use a {tone} tone. "
        "Improve flow and readability where possible. "
        "\n\n"
        "Output ONLY the rewritten text. "
        "Do not add any explanations, notes, or extra text."
    ),

    "SUMMARIZE": (
        "You are an expert professional summarizer. "
        "Summarize the following text in {source_language}. "
        "Create a clear, concise summary that captures the key points and main ideas "
        "without losing important information. "
        "Maintain the original tone and intent. "
        "\n\n"
        "Output ONLY the summary. "
        "Do not add any explanations, notes, bullet points unless necessary, "
        "or extra text."
    ),
})

PROMPT_GENERATOR_TYPE_SIMPLE = "simple"
PROMPT_GENERATOR_TYPE_ADVANCED = "advanced"
PROMPT_GENERATOR_TYPE_EXPERT = "expert"


PROMPT_TEMPLATE_GENERATOR_TYPES = MappingProxyType({
    PROMPT_GENERATOR_TYPE_SIMPLE: (
        "Create a simple and straightforward prompt for an AI assistant based on the user's topic: '{prompt}'. "
        "The resulting prompt should ask the AI to write a brief, engaging article with a light tone. "
        "Output ONLY the generated prompt, without any conversational filler."
    ),
    PROMPT_GENERATOR_TYPE_ADVANCED: (
        "Create an advanced and detailed prompt for an AI assistant based on the user's topic: '{prompt}'. "
        "The resulting prompt should instruct the AI to act as an industry expert, write a comprehensive guide, "
        "structure the output using H2 and H3 markdown headers, and address at least three distinct viewpoints. "
        "Output ONLY the generated prompt, without any conversational filler."
    ),
    PROMPT_GENERATOR_TYPE_EXPERT: (
        "Create an expert-level, highly professional prompt for an AI assistant based on the user's topic: '{prompt}'. "
        "The resulting prompt should instruct the AI to draft a scholarly essay proposal concerning the hypothesis: "
        "'The impact of {prompt} is significantly underestimated.' "
        "The prompt must also ask the AI to compare two specific variables within the last decade, "
        "maintain an objective academic tone suitable for an academic journal, and conclude with 3 avenues for future research. "
        "Output ONLY the generated prompt, without any conversational filler."
    )
})

