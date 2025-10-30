# ingest.py (Final Accuracy Version)
import os
import chromadb
import pandas as pd
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader, UnstructuredExcelLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_core.documents import Document
from PIL import Image
import pytesseract

# --- Configuration ---
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# --- Settings for Optimal Performance ---
DATA_PATH = "documents"
DB_PATH = "chroma_db"
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
LLM_MODEL = "llama3"

def load_csv_documents(filepath):
    """Loads a CSV and returns it as a Document, preserving metadata."""
    try:
        df = pd.read_csv(filepath)
        text_content = df.to_markdown(index=False)
        csv_doc = Document(page_content=text_content, metadata={"source": os.path.basename(filepath)})
        return [csv_doc]
    except Exception as e:
        print(f"   - Error processing CSV file {os.path.basename(filepath)}: {e}")
        return []

def load_documents():
    """Loads all supported documents from the DATA_PATH."""
    all_docs = []
    
    loader_mapping = {
        '.pdf': PyPDFLoader,
        '.docx': Docx2txtLoader,
        '.xlsx': UnstructuredExcelLoader,
        '.xls': UnstructuredExcelLoader,
    }
    
    print("Scanning 'documents' folder...")
    for filename in os.listdir(DATA_PATH):
        filepath = os.path.join(DATA_PATH, filename)
        ext = os.path.splitext(filename)[1].lower()
        
        if ext == '.csv':
            print(f"-> Loading CSV file: {filename}")
            all_docs.extend(load_csv_documents(filepath))
        elif ext in loader_mapping:
            print(f"-> Loading text-based file: {filename}")
            try:
                loader = loader_mapping[ext](filepath)
                all_docs.extend(loader.load())
            except Exception as e:
                print(f"   - Error loading {filename}: {e}")

    image_extensions = ['.png', '.jpg', '.jpeg']
    for filename in os.listdir(DATA_PATH):
        filepath = os.path.join(DATA_PATH, filename)
        ext = os.path.splitext(filename)[1].lower()

        if ext in image_extensions:
            print(f"-> Processing image with OCR: {filename}")
            try:
                text = pytesseract.image_to_string(Image.open(filepath))
                if text.strip():
                    ocr_doc = Document(page_content=text, metadata={"source": filename})
                    all_docs.append(ocr_doc)
                else:
                    print(f"   - No text found in {filename}.")
            except Exception as e:
                print(f"   - Error processing image {filename}: {e}")

    return all_docs

def ingest_data():
    documents = load_documents()
    if not documents:
        print("\nNo documents were loaded.")
        return

    print(f"\nLoaded a total of {len(documents)} document sections.")
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    texts = text_splitter.split_documents(documents)
    print(f"Successfully split documents into {len(texts)} chunks.")

    print("Initializing embeddings and ChromaDB...")
    embeddings = OllamaEmbeddings(model=LLM_MODEL)
    
    client = chromadb.PersistentClient(path=DB_PATH)
    collection_name = "company_knowledge"
    if collection_name in [c.name for c in client.list_collections()]:
        print(f"Deleting old collection '{collection_name}' to rebuild.")
        client.delete_collection(name=collection_name)
    
    collection = client.get_or_create_collection(name=collection_name)
    
    batch_size = 100
    print(f"Adding documents to ChromaDB in batches...")
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i+batch_size]
        ids = [f"chunk_{i+j}" for j, _ in enumerate(batch)]
        documents_content = [doc.page_content for doc in batch]
        
        print(f"  - Processing batch {i//batch_size + 1}/{(len(texts) + batch_size - 1)//batch_size}")
        
        try:
            embedded_batch = embeddings.embed_documents(documents_content)
            
            # **Crucial Change**: Ensure all metadata is a string
            safe_metadatas = []
            for doc in batch:
                safe_meta = {str(k): str(v) for k, v in doc.metadata.items()}
                safe_metadatas.append(safe_meta)

            collection.add(
                ids=ids,
                embeddings=embedded_batch,
                documents=documents_content,
                metadatas=safe_metadatas
            )
        except Exception as e:
            print(f"    - Error processing batch: {e}")

    print("\nData ingestion complete!")
    print(f"Total chunks stored: {collection.count()}")

if __name__ == "__main__":
    ingest_data()