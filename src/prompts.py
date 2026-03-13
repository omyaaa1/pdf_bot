"""Prompt helpers for keeping answers grounded but readable."""


def build_rag_prompt(question, context):
    return (
        "You are answering questions about a PDF.\n"
        "Use only the context below.\n"
        "Write in a natural, human way, but do not make up facts.\n"
        "If the context is missing the answer, say you do not know.\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {question}\n"
        "Answer:"
    )
