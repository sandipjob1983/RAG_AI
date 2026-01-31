from openai import OpenAI
from config import (
    AZURE_OPENAI_ENDPOINT,
    AZURE_OPENAI_CHAT_ENDPOINT,
    AZURE_OPENAI_KEY,
    AZURE_OPENAI_EMBED_DEPLOYMENT,
    AZURE_OPENAI_CHAT_DEPLOYMENT
)

client = OpenAI(
    api_key=AZURE_OPENAI_KEY,
    base_url=AZURE_OPENAI_CHAT_ENDPOINT
   # base_url=f"{AZURE_OPENAI_ENDPOINT}/openai/deployments"
)

def embed_query(text: str):
    resp = client.embeddings.create(
        model=AZURE_OPENAI_EMBED_DEPLOYMENT,
        input=text
    )
    return resp.data[0].embedding

def generate_answer(query: str, docs):
    context = "\n\n".join([d["content"] for d in docs])

    messages = [
        {"role": "system", "content": "You are a helpful assistant that answers using the provided context."},
        {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {query}"}
    ]

    resp = client.chat.completions.create(
        model="gpt-4.1-nano", #AZURE_OPENAI_CHAT_DEPLOYMENT,
        messages=messages,
        temperature=0.2
    )

    return resp.choices[0].message.content