# pdf_bot Documentation

## Abstract

`pdf_bot` is a local Retrieval-Augmented Generation (RAG) project built to answer questions over PDF documents using free models and a simple command-line workflow. The project was developed as a practical from-scratch exercise in document ingestion, chunking, embedding, retrieval, and grounded generation.

This document replaces the earlier raw change log with a cleaner narrative: what the project is, how it was built, what technical issues were solved, and why the current design looks the way it does.

## Author Build Story

This project was built by Om Bute, also referred to here as Ozz, as a hands-on RAG pipeline project rather than a template-based clone.

The core idea was straightforward:

- take a PDF
- turn it into searchable chunks
- store those chunks in a local vector database
- retrieve relevant context for a user query
- generate a final answer grounded in that context

The implementation direction was intentionally practical. Instead of building a heavy application framework first, the project was assembled in working layers:

1. load the document reliably
2. split it into usable retrieval units
3. generate embeddings with a free model
4. persist vectors locally
5. retrieve relevant chunks
6. generate an answer with a free text model
7. wrap everything in a clean one-command entrypoint

That approach kept the project understandable while still producing a working end-to-end RAG system.

## Project Goal

The original goal was to make the existing PDF RAG codebase work with free models only, without rewriting the entire app from scratch.

That goal shaped the architecture:

- keep the code small
- keep the workflow local-first
- avoid unnecessary abstractions
- prefer direct fixes over broad rewrites
- make the project runnable with one clear command

## System Overview

The current pipeline has five main stages:

1. **Document Loading**
   The PDF is loaded with `PyPDFLoader` from LangChain.

2. **Chunking**
   The pages are split into smaller text chunks using `RecursiveCharacterTextSplitter`.

3. **Embedding**
   Chunks are converted into vectors using `sentence-transformers/all-MiniLM-L6-v2`.

4. **Retrieval**
   Chunks are stored in a local Chroma vector store and retrieved with similarity search.

5. **Generation**
   The retrieved context is passed into `google/flan-t5-base`, which generates the final answer.

## Final File Roles

### `main.py`

This is the project-root runner. It gives the cleanest user experience:

```powershell
python main.py
```

It prompts for a question, uses the default bundled PDF, and runs the pipeline.

### `src/rag_pipeline.py`

This is the canonical RAG pipeline implementation. It contains:

- prompt building
- retrieval logic
- answer generation
- the main `run_rag(...)` workflow
- direct CLI support

### `src/rag_pipeling.py`

This file exists only as an explicit error stub. It was the old typoed filename and now intentionally throws a clear error telling the user to switch to `rag_pipeline.py`.

### `src/loader.py`

Responsible for:

- opening the PDF
- loading it into LangChain documents
- splitting it into chunks

### `src/embeddings.py`

Responsible for:

- building the embedding model
- creating the local Chroma vector store
- resetting or reloading the persisted collection

### `src/prompts.py`

Contains the helper prompt used to keep answers grounded in retrieved context.

## Problems Solved During Development

The project did not begin as a clean finished implementation. Several technical problems had to be resolved to make the pipeline work reliably.

### 1. Broken PDF Loader Usage

The loader class name was incorrect. `PyPDFLoader` had to be used correctly so the PDF could be ingested at all.

### 2. Invalid Chroma Integration

The vector-store setup needed to be corrected so that chunk embeddings could actually be persisted and queried through Chroma.

### 3. Missing Working Pipeline

The original pipeline file was not complete enough to run a real end-to-end flow. The missing logic for retrieval and answer generation had to be assembled into a usable CLI pipeline.

### 4. Transformer Compatibility Issues

Older generation logic relied on pipeline behavior that no longer works cleanly with newer `transformers` versions. The implementation was moved to direct tokenizer/model loading and explicit `.generate(...)` usage.

### 5. Offline and Repeat-Run Behavior

The pipeline was adjusted so it prefers local cached models by default. It also supports reuse of the existing vector store to avoid unnecessary rebuilds.

## Why Free Models Were Chosen

The project uses free Hugging Face models because the point was not just to make something work, but to make it accessible and reproducible without paid APIs.

Current default models:

- embeddings: `sentence-transformers/all-MiniLM-L6-v2`
- generation: `google/flan-t5-base`

This keeps the project local-first and easy to run for anyone cloning the repository.

## Command-Line Workflow

### Recommended Root Command

```powershell
python main.py
```

### Root Command With Existing Vector Store Reuse

```powershell
python main.py --reuse-existing-store
```

### Direct Pipeline Command

```powershell
python src/rag_pipeline.py --pdf data/raw/policy.pdf --question "What is this document about?"
```

### If Models Are Not Cached Locally

```powershell
python main.py --reuse-existing-store --allow-downloads
```

## Design Philosophy

This project intentionally does not pretend to be a full production-grade document platform. The design priorities were:

- simple to understand
- easy to run
- local and inexpensive
- modular enough to extend
- honest about what the code is doing

That is why the repo keeps a small `src/` layout, a plain root entrypoint, and a readable sequence from loader to embeddings to retrieval to answer generation.

## Technical Limitations

Like most compact RAG prototypes, this project has real limitations:

- retrieval quality weakens on highly repetitive documents
- answer quality depends heavily on retrieved chunk quality
- the current prompt is intentionally simple
- the project does not yet include a full evaluation harness
- `HuggingFaceEmbeddings` currently emits a deprecation warning and should later move to `langchain_huggingface`

These limitations do not make the project invalid. They define the next engineering steps.

## Research Direction

If this project is extended further, the strongest next improvements would be:

- retrieval evaluation on a fixed benchmark set
- smarter chunking strategies
- metadata-aware retrieval
- better prompt design for grounded summarization
- multi-document support
- a lightweight API or front-end interface

## Build Summary

In practical terms, the project journey was:

- start with a partially broken RAG codebase
- repair ingestion and vector-store integration
- build a working local RAG pipeline
- make the project runnable from the root
- clean the repo for public use
- publish it as a GitHub repository with proper project files

That makes `pdf_bot` more than a toy script. It is a clear, inspectable implementation of a local PDF RAG workflow built from the fundamentals upward.

## Repository Notes

The repository currently includes:

- source code in `src/`
- a root `main.py`
- a `requirements.txt`
- a public `README.md`
- an MIT `LICENSE`
- the sample PDF used during development

Personal workspace memory files were intentionally not included in the GitHub repository.

## Conclusion

`pdf_bot` represents a practical first-principles build of a local PDF RAG system by Om Bute / Ozz. It shows the complete path from PDF ingestion to grounded answer generation while staying compact, readable, and easy to run.

It is a strong foundation for further work in document AI, retrieval systems, and applied LLM engineering.
