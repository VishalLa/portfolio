from __future__ import annotations

from typing import Optional, Literal, List
from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=2000)


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=500)
    history: List[ChatMessage] = Field(default_factory=list, max_length=10)
    session_id: Optional[str] = None
    

class Source(BaseModel):
    file: str
    title: Optional[str] = None
    
    
class ChatResponse(BaseModel):
    answer: str
    sources: List[Source] = Field(default_factory=list)
    suggestions: List[str] = Field(default_factory=list)
