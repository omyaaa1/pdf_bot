# to activate venv C:\Users\butem\Desktop\CODES\rag\venv\Scripts\Activate.ps1

#Load PDF â†’ split into chunks.

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv
import os   
load_dotenv()  #laod env variables.. for(.env)
#will start with 3 fucntions: load_pdf, split_text, and main... and prolly one more to load_split return...
def load_file(file_path):
    loader = PyPDFLoader(file_path)
    documents = loader.load()
    return documents 
def split_text(documents, chunk_size=1000, chunk_overlap=0):
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    chunks = text_splitter.split_documents(documents)
    return chunks
def load_and_split(file_path, chunk_size=1000, chunk_overlap=0):
    documents = load_file(file_path)
    chunks = split_text(documents=documents, chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return documents, chunks
def main():
    file_path = "data/raw/policy.pdf" #so this is the path to the pdf file which will be chunked.
    if not os.path.exists(file_path):
        print(f"File not found: {file_path}")
        return
    documents = load_file(file_path)
    print(f"Loaded {len(documents)}.")
    chunks = split_text(documents=documents, chunk_size=1000, chunk_overlap=0)
    print(f"Split into {len(chunks)} chunnks.")
if __name__ == "__main__":
    main() #here the function is called and the code is executed.
