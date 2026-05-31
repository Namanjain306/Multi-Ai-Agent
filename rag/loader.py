# rag/loader.py

import os
from langchain.document_loaders import PyPDFLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter

class DataLoader:

    def load_file(self, filepath):
        """Loads PDF or TXT file and returns chunks"""
        ext = filepath.split(".")[-1].lower()

        if ext == "pdf":
            loader = PyPDFLoader(filepath)
        elif ext == "txt":
            loader = TextLoader(filepath)
        else:
            raise ValueError("Unsupported file type! Use PDF or TXT.")

        docs = loader.load()

        # Split into chunks
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=800,
            chunk_overlap=200
        )
        chunks = splitter.split_documents(docs)

        return chunks
