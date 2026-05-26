from pydantic import BaseModel

# Requests body

class TranslateRequest(BaseModel):
    source_text: str
    source_language: str
    target_language: str

class RewriteSummarizeRequest(BaseModel):
    source_text: str
    source_language: str
    tone: str | None = None
    
class PromptGenerateRequest(BaseModel):
    prompt: str
    prompt_type: str