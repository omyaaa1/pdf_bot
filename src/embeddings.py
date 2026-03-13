#this is the code to embed the chunks from text form to vector for.
from langchain_community.embeddings import HuggingFaceEmbeddings #this is api thing for embedding.
from langchain_chroma import Chroma
from dotenv import load_dotenv

load_dotenv()
#here will make embedded vector and will stor it in chroma db.

DEFAULT_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


def build_embedding_model(model_name=DEFAULT_EMBEDDING_MODEL, local_files_only=True):
    try:
        return HuggingFaceEmbeddings(
            model_name=model_name,
            model_kwargs={
                "device": "cpu",
                "local_files_only": local_files_only,
            },
            encode_kwargs={"normalize_embeddings": True},
        )
    except Exception as exc:
        location = "local cache" if local_files_only else "Hugging Face"
        raise RuntimeError(
            f"Unable to load embedding model '{model_name}' from {location}. "
            "If the model is not cached, run once with downloads enabled."
        ) from exc


def reset_vectorstore(collection_name="company_docs", persist_directory="vector_store"):
    vectorstore = Chroma(
        persist_directory=persist_directory,
        collection_name=collection_name,
    )
    vectorstore.delete_collection() 


def embed_chunks(
    chunks,
    collection_name="company_docs",
    persist_directory="vector_store",
    model_name=DEFAULT_EMBEDDING_MODEL,
    local_files_only=True,
    reset_collection=False,
):
    print("Embedding chunks and storing in ChromaDB...")
    if not chunks:
        raise ValueError("No chunks provided for embedding.")

    if reset_collection:
        try:
            reset_vectorstore(
                collection_name=collection_name,
                persist_directory=persist_directory,
            )
        except Exception:
            pass

    embedding_model = build_embedding_model(
        model_name=model_name,
        local_files_only=local_files_only,
    )

    #lets us create a chroma vector store and persist it to disk.
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory=persist_directory,
        collection_name=collection_name,
        collection_metadata={"hnsw:space":"cosine"}#this cosine is imp.
    )
    #add documents to vector store...
    return vectorstore


def load_vectorstore(
    collection_name="company_docs",
    persist_directory="vector_store",
    model_name=DEFAULT_EMBEDDING_MODEL,
    local_files_only=True,
):
    embedding_model = build_embedding_model(
        model_name=model_name,
        local_files_only=local_files_only,
    )
    vectorstore = Chroma(
        persist_directory=persist_directory,
        embedding_function=embedding_model,
        collection_name=collection_name
    )
    return vectorstore
