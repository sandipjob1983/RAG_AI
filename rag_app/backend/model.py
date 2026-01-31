from pydantic import BaseModel
from typing import List, Any

class AskRequest(BaseModel):
    query: str

class AskResponse(BaseModel):
    answer: str
    sources: List[Any]