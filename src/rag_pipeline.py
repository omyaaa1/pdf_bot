import argparse
import os
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

try:
    from loader import load_and_split
    from embeddings import DEFAULT_EMBEDDING_MODEL, embed_chunks
    from prompts import build_rag_prompt
except ImportError:
    from .loader import load_and_split
    from .embeddings import DEFAULT_EMBEDDING_MODEL, embed_chunks
    from .prompts import build_rag_prompt


def build_prompt(question, context):
    return build_rag_prompt(question=question, context=context)


def retrieve_context(vectorstore, question, k=4):
    retriever = vectorstore.as_retriever(search_kwargs={"k": k})
    docs = retriever.invoke(question)
    context = "\n\n".join([doc.page_content for doc in docs])
    return docs, context


def generate_answer(question, context, model_name="google/flan-t5-base", local_files_only=True):
    try:
        tokenizer = AutoTokenizer.from_pretrained(model_name, local_files_only=local_files_only)
        model = AutoModelForSeq2SeqLM.from_pretrained(model_name, local_files_only=local_files_only)
    except Exception as exc:
        location = "local cache" if local_files_only else "Hugging Face"
        raise RuntimeError(
            f"Unable to load generator model '{model_name}' from {location}. "
            "If the model is not cached, run once with downloads enabled."
        ) from exc

    prompt = build_prompt(question=question, context=context)
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=2048)
    output_ids = model.generate(
        **inputs,
        max_new_tokens=200,
        do_sample=False
    )
    return tokenizer.decode(output_ids[0], skip_special_tokens=True).strip()


def run_rag(
    file_path,
    question,
    chunk_size=1000,
    chunk_overlap=100,
    collection_name="company_docs",
    persist_directory="vector_store",
    model_name="google/flan-t5-base",
    embedding_model=DEFAULT_EMBEDDING_MODEL,
    local_files_only=True,
    reset_collection=True,
    k=4,
):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PDF not found: {file_path}")

    documents, chunks = load_and_split(
        file_path=file_path,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    print(f"Loaded {len(documents)} pages.")
    print(f"Created {len(chunks)} chunks.")

    vectorstore = embed_chunks(
        chunks=chunks,
        collection_name=collection_name,
        persist_directory=persist_directory,
        model_name=embedding_model,
        local_files_only=local_files_only,
        reset_collection=reset_collection,
    )

    docs, context = retrieve_context(vectorstore=vectorstore, question=question, k=k)
    if not docs:
        return "No relevant chunks found.", []

    answer = generate_answer(
        question=question,
        context=context,
        model_name=model_name,
        local_files_only=local_files_only,
    )
    return answer, docs


def main():
    parser = argparse.ArgumentParser(description="Simple local/free RAG pipeline for PDFs.")
    parser.add_argument("--pdf", default="data/raw/sample.pdf", help="Path to PDF file.")
    parser.add_argument("--question", required=True, help="Question to ask.")
    parser.add_argument("--chunk-size", type=int, default=1000, help="Chunk size.")
    parser.add_argument("--chunk-overlap", type=int, default=100, help="Chunk overlap.")
    parser.add_argument("--collection-name", default="company_docs", help="Chroma collection name.")
    parser.add_argument("--persist-directory", default="vector_store", help="Chroma persist directory.")
    parser.add_argument("--model", default="google/flan-t5-base", help="Free HF model id.")
    parser.add_argument("--embedding-model", default=DEFAULT_EMBEDDING_MODEL, help="Embedding model id.")
    parser.add_argument("--k", type=int, default=4, help="Number of chunks to retrieve.")
    parser.add_argument("--allow-downloads", action="store_true", help="Allow Hugging Face downloads if models are not cached.")
    parser.add_argument("--reuse-existing-store", action="store_true", help="Reuse existing Chroma collection instead of rebuilding it.")
    args = parser.parse_args()

    answer, docs = run_rag(
        file_path=args.pdf,
        question=args.question,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
        collection_name=args.collection_name,
        persist_directory=args.persist_directory,
        model_name=args.model,
        embedding_model=args.embedding_model,
        local_files_only=not args.allow_downloads,
        reset_collection=not args.reuse_existing_store,
        k=args.k,
    )

    print("\nAnswer:")
    print(answer)
    print("\nTop Sources:")
    for i, doc in enumerate(docs[:4], start=1):
        source = doc.metadata.get("source", "unknown")
        page = doc.metadata.get("page", "unknown")
        print(f"{i}. {source} (page {page})")


if __name__ == "__main__":
    main()
