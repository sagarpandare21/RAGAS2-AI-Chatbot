import chromadb
from backend.app.config import CHROMA_DB_PATH
from backend.app.services.embedding import generate_embeddings

client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

collection = client.get_or_create_collection(
    name="ragas2_documents"
)


def add_documents(chunks, document_name, source_name=None):

    if not chunks:
        return 0

    embeddings = generate_embeddings(chunks)

    ids = [
        f"{document_name}_{i}"
        for i in range(len(chunks))
    ]

    metadatas = [
        {
            "document": source_name or document_name,
            "chunk": i
        }
        for i in range(len(chunks))
    ]

    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(chunks)


def search_documents(query, top_k=3):

    total_documents = collection.count()

    if total_documents == 0:
        return {
            "documents": [[]],
            "metadatas": [[]],
            "distances": [[]]
        }

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    query_embedding = generate_embeddings([query])

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(top_k, total_documents),
        include=["documents", "metadatas", "distances"]
    )

    return results
def list_documents():
    results = collection.get(include=["metadatas"])

    documents = {}

    for metadata in results["metadatas"]:
        name = metadata.get("document", "Unknown")
        documents[name] = documents.get(name, 0) + 1

    return [
        {"name": name, "chunks": count}
        for name, count in documents.items()
    ]


def delete_document(document_name):
    results = collection.get(
        where={"document": document_name}
    )

    ids = results["ids"]

    if ids:
        collection.delete(ids=ids)

    return len(ids)