from azure.search.documents import SearchClient
from azure.core.credentials import AzureKeyCredential
from config import AZURE_SEARCH_ENDPOINT, AZURE_SEARCH_KEY, AZURE_SEARCH_INDEX
from llm import embed_query

search_client = SearchClient(
    endpoint=AZURE_SEARCH_ENDPOINT,
    index_name=AZURE_SEARCH_INDEX,
    credential=AzureKeyCredential(AZURE_SEARCH_KEY)
)

def retrieve_documents(query: str, k: int = 5):
    vector = embed_query(query)

    results = search_client.search(
        search_text=query,
        vector_queries=[
            {
                "kind": "vector",
                "vector": vector,
                "fields": "embedding",
                "k": k
            }
        ],
        top=k
    )

    docs = []
    for r in results:
        docs.append({
            "content": r.get("content"),
            "metadata": r.get("metadata"),
            "filepath": r.get("filepath")
        })

    return docs