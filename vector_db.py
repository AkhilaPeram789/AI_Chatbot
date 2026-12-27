
from chunking import create_chunks
from document import extract_pdf
import chromadb
from sentence_transformers import SentenceTransformer

# Load PDF
pages = extract_pdf("data/syllabus.pdf")

# Create chunks
chunks = create_chunks(pages)

print("Total chunks:", len(chunks))

# Load embedding model
print("Loading embedding model...")

model = SentenceTransformer("all-MiniLM-L6-v2")

# Create ChromaDB database
client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_or_create_collection(
    name="ai_data_science_documents"
)

# Store chunks
for i, chunk in enumerate(chunks):

    embedding = model.encode(chunk["text"]).tolist()

    collection.upsert(
        ids=[str(i)],
        documents=[chunk["text"]],
        embeddings=[embedding],
        metadatas=[{"page": chunk["page"]}]
    )

print("Documents stored successfully!")
print("Total stored chunks:", collection.count())
