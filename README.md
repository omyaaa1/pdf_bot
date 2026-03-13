# pdf_bot

A local Retrieval-Augmented Generation (RAG) project for asking questions about PDF documents with free Hugging Face models.

## What It Does

- Loads a PDF with LangChain's `PyPDFLoader`
- Splits pages into retrieval chunks
- Embeds chunks with `sentence-transformers/all-MiniLM-L6-v2`
- Stores vectors locally in Chroma
- Answers questions with `google/flan-t5-base`
- Runs in a single command through the project root `main.py`

## Why This Project Exists

This repository is a compact, local-first RAG implementation designed to show the core moving parts clearly:

- document ingestion
- chunking
- embedding
- retrieval
- grounded generation

It favors readability and a direct command-line workflow over framework-heavy abstractions.

## Tech Stack

- Python 3.11
- LangChain
- ChromaDB
- Sentence Transformers
- Hugging Face Transformers

## Project Structure

```text
pdf_bot/
|-- data/
|   `-- raw/
|       `-- policy.pdf
|-- notebooks/
|   `-- pdf_rag_dev.ipynb
|-- src/
|   |-- embeddings.py
|   |-- loader.py
|   |-- main.py
|   |-- prompts.py
|   |-- rag_pipeline.py
|   `-- rag_pipeling.py
|-- all_documentation.md
|-- main.py
`-- requirements.txt
```

## Setup

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

The clean root command is:

```powershell
.venv\Scripts\python main.py --reuse-existing-store
```

This prompts once for your question and runs the bot against `data/raw/policy.pdf`.

If the required models are not cached locally yet:

```powershell
.venv\Scripts\python main.py --reuse-existing-store --allow-downloads
```

You can also skip the prompt:

```powershell
.venv\Scripts\python main.py --question "What is this document about?" --reuse-existing-store
```

## Rename Note

The old typoed module name `rag_pipeling.py` is intentionally kept only as an error stub. If you run it directly, it fails with a clear message telling you to use `rag_pipeline.py` or the root `main.py`.

## Pipeline Flow

1. Load the PDF
2. Split pages into chunks
3. Embed chunks into a local Chroma collection
4. Retrieve the top-k chunks for the question
5. Generate an answer from retrieved context only

## Notes On Quality

This is a functional local RAG prototype, not a finished production system.

- It uses free local models by default.
- Retrieval quality is weaker on highly repetitive documents.
- Answer accuracy depends heavily on whether the right chunks are retrieved.

In an informal benchmark on the bundled synthetic PDF, the current strict score was about `43%` on page-specific and summary-style questions. That limitation is documented here rather than hidden, because the repo should be honest about what it does well and where it still needs work.

## Future Improvements

- improve retrieval for repetitive documents
- add evaluation scripts and benchmarks
- switch to `langchain_huggingface` to remove the current embedding deprecation warning
- support multiple PDFs and richer document metadata
- expose a lightweight API or web UI

## License

MIT
