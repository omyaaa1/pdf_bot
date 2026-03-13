"""Small package wrapper around the existing PDF RAG scripts."""

from .embeddings import DEFAULT_EMBEDDING_MODEL, embed_chunks, load_vectorstore
from .loader import load_and_split, load_file, split_text
from .rag_pipeline import run_rag

__all__ = [
    "DEFAULT_EMBEDDING_MODEL",
    "embed_chunks",
    "load_and_split",
    "load_file",
    "load_vectorstore",
    "run_rag",
    "split_text",
]
