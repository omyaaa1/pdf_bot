# all_documentation.md

## Objective
Make the existing PDF RAG codebase run with free models only, without rebuilding the entire app.

## Final Status
- Working now.
- `loader.py` runs successfully.
- `rag_pipeling.py` runs end-to-end on `data/raw/policy.pdf`.
- `rag_pipeling.py` now works with cached local models by default and does not require live Hugging Face access on each run.

## What Was Broken
- `PyPdfLoader` class name was incorrect (`PyPDFLoader` is correct).
- Chroma integration used invalid import and constructor usage.
- `rag_pipeling.py` was empty, so no end-to-end flow existed.
- Runtime dependencies for RAG stack were missing from the environment.
- `transformers` v5 no longer supports the old pipeline task string `text2text-generation`.

## Changes Made

### 1) `src/loader.py`
- Fixed import:
  - `from langchain_community.document_loaders import PyPDFLoader`
- Fixed loader class usage:
  - `loader = PyPDFLoader(file_path)`
- Added helper function:
  - `load_and_split(file_path, chunk_size=1000, chunk_overlap=0)`
- Added file existence check in `main()` to avoid crash on missing PDF.

### 2) `src/embeddings.py`
- Fixed Chroma import:
  - `from langchain_chroma import Chroma`
- Reworked embedding function to valid LangChain Chroma usage:
  - `Chroma.from_documents(...)`
- `embed_chunks(...)` now:
  - validates non-empty chunks
  - stores vectors in persistent directory (`vector_store` by default)
  - returns vectorstore instance
- Added `load_vectorstore(...)` for reloading persisted collection.

### 3) `src/rag_pipeling.py`
Implemented minimal working RAG pipeline:
- CLI args for PDF path, question, chunk params, collection, persist dir, model
- Added args for embedding model, retrieval depth, offline/download mode, and vector store reuse
- Flow:
  - load PDF
  - split chunks
  - embed/store in Chroma
  - retrieve top-k chunks
  - generate answer from retrieved context
- Free local model default:
  - `google/flan-t5-base`
- Prints final answer and top source pages.
- Loads models from local cache by default; use `--allow-downloads` only when you want to fetch missing models.

### 5) Offline/Repeat-Run Robustness
- Embedding model load now uses local cache by default.
- Generator model load now uses local cache by default.
- Re-running the pipeline resets the Chroma collection unless `--reuse-existing-store` is passed, so vectors do not silently duplicate.
- Added clearer runtime errors when a required model is not already cached locally.

### 4) Transformer Compatibility Fix
- Replaced pipeline-based generation with direct model/tokenizer generation:
  - `AutoTokenizer.from_pretrained(...)`
  - `AutoModelForSeq2SeqLM.from_pretrained(...)`
  - `.generate(...)`
- This avoids `KeyError: Unknown task text2text-generation` on newer `transformers`.

## Dependency Installation Completed
Installed required packages in `.venv`:
- `langchain`
- `langchain-community`
- `langchain-chroma`
- `langchain-text-splitters`
- `pypdf`
- `transformers`
- `sentence-transformers`
- `python-dotenv`
- `chromadb`

## Validation Done
- Syntax check passed:
  - `python -m py_compile src/loader.py src/embeddings.py src/rag_pipeling.py`
- CLI validation passed:
  - `python src/rag_pipeling.py --help`
- End-to-end run passed on your file:
  - `python src/rag_pipeling.py --pdf data/raw/policy.pdf --question "Summarize this document in 5 bullet points"`
- Offline cached-model run passed in current environment:
  - `python src/rag_pipeling.py --pdf data/raw/policy.pdf --question "What is this document about?"`
- Loader run passed:
  - `python src/loader.py`
  - Output:
    - `Loaded 500.`
    - `Split into 500 chunnks.`

## Exact Files Updated
- `src/loader.py`
- `src/embeddings.py`
- `src/rag_pipeling.py`
- `all_documentation.md`

## How To Run
From project root:

```powershell
.venv\Scripts\python src\rag_pipeling.py --pdf data\raw\policy.pdf --question "What is this document about?"
```

If the required models are not already cached locally and you want to fetch them:

```powershell
.venv\Scripts\python src\rag_pipeling.py --pdf data\raw\policy.pdf --question "What is this document about?" --allow-downloads
```

## Notes
- This is intentionally minimal and working-focused.
- I did not undo your existing structure/comments.
- You can now build the rest of your app logic on top of this pipeline.
- Warning seen during run: low free disk for HuggingFace cache (model download is large).
- Current runtime still shows a LangChain deprecation warning for `HuggingFaceEmbeddings`; functionality is fine, but switching to `langchain_huggingface` later would remove that warning.

---

## Append - Open Source Readiness Pass

This section was added after the initial fix pass to make the `src/` folder feel more complete and easier to open-source, without removing or renaming the files that already work.

### 6) Added Missing Support Files In `src/`

#### `src/__init__.py`
- Added package exports so the project can be imported more cleanly.
- Exposes the current working functions instead of changing your file layout.
- This helps if someone later wants to do:

```python
from src import run_rag, load_and_split, embed_chunks
```

#### `src/main.py`
- Added a clean entrypoint file that calls the existing `rag_pipeling.py`.
- This keeps your current file untouched and usable, but gives the repo a more normal top-level runnable module for open-source users.
- You can now run either:

```powershell
.venv\Scripts\python src\rag_pipeling.py --help
```

or

```powershell
.venv\Scripts\python src\main.py --help
```

#### `src/prompts.py`
- Added a small prompt helper module.
- This keeps the answer style logic in one place instead of burying it directly in the pipeline file.
- The prompt was made a bit more natural/human while still grounded in retrieved context only.

### 7) Kept Your Existing Structure Intact
- I did not rename `rag_pipeling.py`, even though the filename is not ideal, because it is already working and you asked not to break working things.
- I did not delete any comments or rewrite your style into some generic "clean architecture" version.
- I only added small support files around the code you already wrote so it still feels like your project.

### 8) Free-Only Direction
- The pipeline still uses free models only:
  - embeddings: `sentence-transformers/all-MiniLM-L6-v2`
  - generation: `google/flan-t5-base`
- Both are now loaded from local cache by default.
- Downloads are optional and only happen if you explicitly use:

```powershell
--allow-downloads
```

This makes the default behavior closer to "free and local" instead of "free but silently depends on the internet."

### 9) Human-Style Output Direction
- The answer prompt now tells the model to respond more naturally.
- This is still minimal and safe:
  - no made-up facts
  - no answer outside context
  - still RAG-first behavior
- This should make outputs feel less robotic while keeping your original simple setup.

### 10) Extra Validation Done After This Pass
- Package syntax validation passed:
  - `python -m py_compile src/loader.py src/embeddings.py src/rag_pipeling.py src/main.py src/prompts.py src/__init__.py`
- Clean entrypoint validation passed:
  - `python src/main.py --help`
- End-to-end run still passed after the added files:
  - `python src/rag_pipeling.py --pdf data/raw/policy.pdf --question "Give me a short human summary of this document."`

### 11) Files Added In This Pass
- `src/__init__.py`
- `src/main.py`
- `src/prompts.py`

### 12) Current State
- Existing working code is still working.
- `src/` now has a better shape for sharing publicly.
- The project is still small, simple, and yours.
- Nothing important was deleted or replaced.

---

## Append - Root Runner Pass

### 13) Added Root `main.py`
- Added a project-root `main.py` so the bot can be started more cleanly with one command:

```powershell
.venv\Scripts\python main.py
```

- This file does not replace the current pipeline.
- It acts as a thin runner around `src/rag_pipeling.py`.

### 14) What The New Root Runner Does
- Uses `data/raw/policy.pdf` by default.
- Prompts once for the user's question if `--question` is not passed.
- Calls the existing `run_rag(...)` flow.
- Prints the final answer and top source pages.

### 15) Supported Root Runner Options
- `--pdf` to override the default PDF file
- `--question` to skip the prompt and pass the question directly
- `--allow-downloads` if models are not cached locally
- `--reuse-existing-store` to avoid rebuilding the vector store

### 16) Why This Change Was Made
- You wanted the bot to feel nicer to run, closer to:

```powershell
python main.py
```

- This gives a cleaner entrypoint without changing the existing working pipeline files.

---

## Append - Cleanup Pass

### 17) Project Cleanup
- Removed generated Python cache folders:
  - root `__pycache__/`
  - `src/__pycache__/`
- Removed the empty `models/` directory because it was not being used by the current pipeline.

### 18) Added `.gitignore`
- Added a root `.gitignore` to keep generated/local-only files out of the project view.
- It currently ignores:
  - `__pycache__/`
  - Python bytecode files
  - `.venv/`
  - `.env`
  - `vector_store/`
  - `.vscode/`

### 19) Cleanup Outcome
- Runtime code was not changed.
- The project root is cleaner.
- Regenerated cache files should now stay out of version control noise.

---

## Append - GitHub Readiness Pass

### 20) Professionalized Repository Layout
- Added a proper `README.md` with setup, usage, project structure, limitations, and roadmap sections.
- Added `requirements.txt` so the environment can be recreated without guessing packages.
- Added an MIT `LICENSE`.
- Added a GitHub Actions workflow at `.github/workflows/ci.yml` for a basic syntax check on pushes and pull requests.

### 21) Proper RAG Pipeline Module
- Added `src/rag_pipeline.py` as the canonical pipeline module.
- Kept `src/rag_pipeling.py` as a compatibility wrapper so older commands still work.
- Updated imports so the root runner and package exports now point at the canonical pipeline module.

### 22) Source Cleanup For Public Readability
- Cleaned `src/loader.py` and `src/embeddings.py` so comments and docstrings are clearer for public readers.
- Simplified `src/main.py` into a clean package entrypoint.
- Kept the current working CLI behavior intact.

### 23) Repository Hygiene
- Expanded `.gitignore` to cover notebook checkpoints and OS clutter in addition to existing local-only files.
- Kept personal workspace memory files out of the repo.

### 24) Public Positioning
- The repository is now framed as a compact local-first PDF RAG project.
- The README is intentionally honest about the current retrieval/accuracy limits instead of over-claiming performance.

---

## Append - Pipeline Rename Pass

### 25) Renamed Core Pipeline Module
- Renamed the main pipeline module from `src/rag_pipeling.py` to `src/rag_pipeline.py`.
- Updated imports so the root runner and package entrypoints now use the corrected filename.

### 26) Old Typoed Entrypoint Now Fails Explicitly
- `src/rag_pipeling.py` now raises a clear runtime error.
- This prevents the old typoed filename from being used silently and tells the user what to run instead.

### 27) Current Command Direction
- Preferred root command:

```powershell
.venv\Scripts\python main.py --reuse-existing-store
```

- Direct pipeline command:

```powershell
.venv\Scripts\python src\rag_pipeline.py --pdf data\raw\policy.pdf --question "What is this document about?"
```

### 28) GitHub Push Adjustment
- The GitHub repository was created successfully as `pdf_bot`.
- The initial push was blocked because the current GitHub token does not have `workflow` scope.
- To complete the push cleanly, `.github/workflows/ci.yml` was removed from the repo contents for now.
- The project can still be pushed and used normally; CI can be added later with a token that has workflow permissions.
