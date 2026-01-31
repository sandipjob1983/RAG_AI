from hybrideSearch import retrieve_documents
from llm import generate_answer

def answer_question(query: str):
    docs = retrieve_documents(query, k=5)

    if not docs:
        return "I couldn't find any relevant documents.", []

    answer = generate_answer(query, docs)
    return answer, docs