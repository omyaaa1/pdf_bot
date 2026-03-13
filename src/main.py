"""Clean entrypoint for running the existing RAG pipeline."""

try:
    from rag_pipeline import main
except ImportError:
    from .rag_pipeline import main


if __name__ == "__main__":
    main()

#workflow.
""" What happens is:                                                                                             
                                                                                                               
  - main.py calls rag_pipeline.py                                                                              
  - rag_pipeline.py imports and uses loader.py                                                                 
  - rag_pipeline.py imports and uses embeddings.py                                                             
  - rag_pipeline.py imports and uses prompts.py  """

#.venv\Scripts\python src\main.py --pdf data\raw\policy.pdf --question "What is this document about?"


## run this thing using :
# .venv\Scripts\python main.py --reuse-existing-store 
# .venv\Scripts\python main.py --reuse-existing-store --allow-downloads 
