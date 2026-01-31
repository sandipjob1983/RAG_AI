from fastapi import FastAPI
from model import AskRequest, AskResponse
from rag import answer_question

app = FastAPI()

@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest):
    answer, sources = answer_question(request.query)
    return AskResponse(answer=answer, sources=sources)