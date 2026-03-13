# pdf_bot

A local Retrieval-Augmented Generation (RAG) project for asking questions about PDF documents with free Hugging Face models.

## Overview

`pdf_bot` is a compact, local-first PDF question-answering project that demonstrates the core RAG workflow clearly:

- document ingestion
- chunking
- embedding
- retrieval
- grounded generation

It is built to stay simple, readable, and easy to run from the command line.

## Features

- PDF loading with LangChain's `PyPDFLoader`
- text chunking for retrieval
- local vector storage with ChromaDB
- free embedding model via Sentence Transformers
- free answer generation model via Hugging Face Transformers
- single-command project entrypoint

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

## Installation

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

From the project root:

```powershell
python main.py
```

If you want to run the pipeline entrypoint directly from `src`:

```powershell
python src/main.py --question "What is this document about?"
```

## How It Works

1. Load the PDF
2. Split pages into chunks
3. Embed chunks into a local Chroma collection
4. Retrieve the top-k chunks for the question
5. Generate an answer from retrieved context

## Use Cases

- local PDF question answering
- lightweight RAG experimentation
- learning the basics of retrieval-augmented generation
- building a foundation for a larger document assistant

## License

This project is licensed under the MIT License.

You are free to use, modify, distribute, and build on top of this project, subject to the terms in the [`LICENSE`](C:\Users\butem\Desktop\CODES\pdf_bot\LICENSE) file.

## Support

If this project helped you, consider starring the repository on GitHub. It helps the project get discovered and signals that the work was useful.

## Future Scope

- improve retrieval quality for repetitive documents
- add evaluation scripts and benchmarks
- support multiple PDFs
- add an API or web interface
- improve answer formatting and source presentation
