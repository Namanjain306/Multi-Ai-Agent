# rag/embedder.py

from langchain.embeddings import HuggingFaceEmbeddings

class Embedder:
    def __init__(self):
        print("[Embedder] Loading embedding model...")

        # You can switch model here
        self.model = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )

    def embed(self, text: str):
        """Return vector embedding for a string."""
        return self.model.embed_query(text)

    def embed_batch(self, texts: list):
        """Return embeddings for a batch."""
        return [self.embed(t) for t in texts]
