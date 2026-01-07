from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class ChatRequest(BaseModel):
    session_id: Optional[str] = None
    message: str
    top_k: int = 5

class Source(BaseModel):
    file: str
    row_index: int

class ChatResponse(BaseModel):
    session_id: str
    answer: str
    sources: List[Source]

class HealthResponse(BaseModel):
    status: str

class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str