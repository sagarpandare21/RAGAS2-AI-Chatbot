from sentence_transformers import SentenceTransformer

from backend.app.config import EMBEDDING_MODEL

# Load embedding model
model = SentenceTransformer(EMBEDDING_MODEL)


def generate_embeddings(texts):
    """
    Convert text into numerical embeddings.
    """

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        show_progress_bar=False
    )

    return embeddings.tolist()


def generate_single_embedding(text):
    """
    Generate embedding for a single text.
    """

    embedding = model.encode(
        text,
        convert_to_numpy=True
    )

    return embedding.tolist()