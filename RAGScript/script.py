import os
import requests
from msal import ConfidentialClientApplication
from azure.core.credentials import AzureKeyCredential
from azure.search.documents import SearchClient
from azure.search.documents.indexes.models import Vector
from azure.identity import DefaultAzureCredential
import tiktoken
import uuid

# ---------------------------------------------------------
# CONFIG
# ---------------------------------------------------------
TENANT_ID = os.getenv("TENANT_ID")
CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")

SHAREPOINT_SITE_ID = os.getenv("SHAREPOINT_SITE_ID")
DRIVE_ID = os.getenv("DRIVE_ID")  # Document Library ID

AZURE_OPENAI_ENDPOINT = os.getenv("AZURE_OPENAI_ENDPOINT")
AZURE_OPENAI_KEY = os.getenv("AZURE_OPENAI_KEY")
EMBED_MODEL = "text-embedding-3-large"

SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT")
SEARCH_KEY = os.getenv("SEARCH_KEY")
SEARCH_INDEX = "documents-index"

# ---------------------------------------------------------
# AUTHENTICATE TO GRAPH
# ---------------------------------------------------------
def get_graph_token():
    authority = f"https://login.microsoftonline.com/{TENANT_ID}"
    app = ConfidentialClientApplication(
        CLIENT_ID,
        authority=authority,
        client_credential=CLIENT_SECRET
    )
    token = app.acquire_token_for_client(scopes=["https://graph.microsoft.com/.default"])
    return token["access_token"]

# ---------------------------------------------------------
# GET FILE LIST FROM SHAREPOINT
# ---------------------------------------------------------
def list_sharepoint_files():
    token = get_graph_token()
    url = f"https://graph.microsoft.com/v1.0/sites/{SHAREPOINT_SITE_ID}/drives/{DRIVE_ID}/root/children"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()["value"]

# ---------------------------------------------------------
# DOWNLOAD FILE CONTENT
# ---------------------------------------------------------
def download_file(file_id):
    token = get_graph_token()
    url = f"https://graph.microsoft.com/v1.0/sites/{SHAREPOINT_SITE_ID}/drives/{DRIVE_ID}/items/{file_id}/content"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.content.decode("utf-8", errors="ignore")

# ---------------------------------------------------------
# CHUNKING FUNCTION
# ---------------------------------------------------------
def chunk_text(text, max_tokens=500):
    enc = tiktoken.get_encoding("cl100k_base")
    tokens = enc.encode(text)

    chunks = []
    for i in range(0, len(tokens), max_tokens):
        chunk_tokens = tokens[i:i + max_tokens]
        chunk_text = enc.decode(chunk_tokens)
        chunks.append(chunk_text)

    return chunks

# ---------------------------------------------------------
# GENERATE EMBEDDINGS
# ---------------------------------------------------------
def generate_embedding(text):
    url = f"{AZURE_OPENAI_ENDPOINT}/openai/deployments/{EMBED_MODEL}/embeddings?api-version=2024-02-01"
    headers = {
        "Content-Type": "application/json",
        "api-key": AZURE_OPENAI_KEY
    }
    payload = {"input": text}
    response = requests.post(url, headers=headers, json=payload)
    response.raise_for_status()
    return response.json()["data"][0]["embedding"]

# ---------------------------------------------------------
# UPLOAD TO AZURE SEARCH
# ---------------------------------------------------------
def upload_to_search(docs):
    client = SearchClient(
        endpoint=SEARCH_ENDPOINT,
        index_name=SEARCH_INDEX,
        credential=AzureKeyCredential(SEARCH_KEY)
    )
    result = client.upload_documents(documents=docs)
    return result

# ---------------------------------------------------------
# MAIN INGESTION PIPELINE
# ---------------------------------------------------------
def run_ingestion():
    files = list_sharepoint_files()
    all_docs = []

    for f in files:
        if "file" not in f:
            continue  # skip folders

        print(f"Processing: {f['name']}")

        content = download_file(f["id"])
        chunks = chunk_text(content)

        for chunk in chunks:
            embedding = generate_embedding(chunk)

            doc = {
                "id": str(uuid.uuid4()),
                "fileName": f["name"],
                "fileId": f["id"],
                "content": chunk,
                "embedding": embedding,
                "organizationId": "Finance",  # example
                "allowedGroups": ["group-id-1", "group-id-2"],
                "allowedUsers": [],
            }

            all_docs.append(doc)

    upload_to_search(all_docs)
    print("Ingestion complete.")

# ---------------------------------------------------------
# RUN
# ---------------------------------------------------------
if __name__ == "__main__":
    run_ingestion()