import os
import time
from pypdf import PdfReader
from docx import Document
from openai import OpenAI
from pinecone import Pinecone, ServerlessSpec
from tqdm import tqdm
from dotenv import load_dotenv

load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Initialize Pinecone client
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

MODEL = "text-embedding-3-small"  # Updated to newer model (2025)
CHUNK_SIZE = 1024
OVERLAP = 50
BATCH_SIZE = 32

def extract_text(file_path):
    """Extract text from PDF or DOCX files"""
    _, file_extension = os.path.splitext(file_path)
    if file_extension.lower() == '.pdf':
        return extract_text_from_pdf(file_path)
    elif file_extension.lower() == '.docx':
        return extract_text_from_docx(file_path)
    else:
        return None

def extract_text_from_pdf(file_path):
    """Extract text from PDF file"""
    with open(file_path, 'rb') as file:
        pdf = PdfReader(file)
        return " ".join(page.extract_text() for page in pdf.pages)

def extract_text_from_docx(file_path):
    """Extract text from DOCX file"""
    doc = Document(file_path)
    return " ".join(paragraph.text for paragraph in doc.paragraphs)

def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=OVERLAP):
    """Split text into overlapping chunks"""
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        if end > len(text):
            end = len(text)
        chunks.append(text[start:end])
        start = end - overlap
    return chunks

def get_embeddings(chunks):
    """Generate embeddings for text chunks using OpenAI"""
    all_embeddings = []
    for i in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[i:i+BATCH_SIZE]
        res = client.embeddings.create(input=batch, model=MODEL)
        all_embeddings.extend([record.embedding for record in res.data])
    return all_embeddings

def process_document(file_path, index):
    """Process a document and upsert to Pinecone"""
    filename = os.path.basename(file_path)
    print(f"Processing {filename}...")
    text = extract_text(file_path)
    if text:
        chunks = chunk_text(text)
        print(f"Created {len(chunks)} chunks.")

        print("Generating embeddings...")
        embeddings = get_embeddings(chunks)
        print(f"Generated {len(embeddings)} embeddings.")

        print("Upserting to Pinecone...")
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            vector_id = f"{filename}_chunk_{i}"
            metadata = {
                "filename": filename,
                "chunk_index": i,
                "text": chunk[:1000]  # Store first 1000 chars as metadata
            }
            index.upsert(vectors=[(vector_id, embedding, metadata)])
            print(f"Upserted chunk {i+1}/{len(chunks)}")

        print(f"Indexed {len(chunks)} chunks from {filename}")
    else:
        print(f"Could not extract text from {filename}")

def create_or_update_index():
    """Create or connect to Pinecone index"""
    index_name = os.getenv('PINECONE_INDEX_NAME', 'semantic-search-openai')

    if index_name not in pc.list_indexes().names():
        print(f"Creating new index: {index_name}")
        spec = ServerlessSpec(cloud="aws", region="us-east-1")
        pc.create_index(
            name=index_name,
            dimension=1536,  # dimension for text-embedding-3-small
            metric='cosine',
            spec=spec
        )
        while not pc.describe_index(index_name).status['ready']:
            time.sleep(1)

    return pc.Index(index_name)

def process_documents_folder(folder_path):
    """Process all documents in a folder"""
    index = create_or_update_index()

    documents = [f for f in os.listdir(folder_path) if f.lower().endswith(('.pdf', '.docx'))]
    if documents:
        for doc in documents:
            file_path = os.path.join(folder_path, doc)
            process_document(file_path, index)
        print("Indexing complete!")
        print(index.describe_index_stats())
    else:
        print("No suitable documents found in the folder.")

if __name__ == "__main__":
    documents_folder = "./documents"
    process_documents_folder(documents_folder)
