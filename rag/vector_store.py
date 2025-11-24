# rag/vector_store.py

import os
from langchain.vectorstores import Chroma

class VectorStore:
    def __init__(self, embedder, persist_dir="rag_db"):
        self.embedder = embedder

        self.db = Chroma(
            collection_name="rag_collection",
            embedding_function=self.embedder.model,
            persist_directory=persist_dir
        )

    def add_documents(self, docs):
        print("[VectorStore] Adding documents...")
        self.db.add_documents(docs)
        self.db.persist()
        print("[VectorStore] Documents saved.")

    def search(self, query, k=3):
        print("[VectorStore] Searching...")
        results = self.db.similarity_search(query, k=k)
