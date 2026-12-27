
import chromadb
import ollama
from sentence_transformers import SentenceTransformer

# Load embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Connect to existing database
client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_collection(
    name="ai_data_science_documents"
)


def ask_question(question):

    # Convert question into embedding
    question_embedding = model.encode(question).tolist()

    # Search relevant PDF chunks
    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=3
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]

    context = ""

    for i, text in enumerate(documents):
        page = metadatas[i]["page"]

        context += f"\nPage {page}:\n{text}\n"

    # Ask local AI model
    response = ollama.chat(
        model="qwen2.5:1.5b",
        messages=[
            {
                "role": "system",
                "content": (
                    "Answer using only the provided document context. "
                    "If the answer is not available in the context, "
                    "say that the document does not contain the answer. "
                    "Do not invent information."
                )
            },
            {
                "role": "user",
                "content": f"""
                Document context:
                {context}

                Question: {question}
                """
            }
        ]
    )

    print("\nANSWER:")
    print(response["message"]["content"])

    print("\nSOURCE PAGES:")

    for page in sorted(set(item["page"] for item in metadatas)):
        print("Page:", page)


if __name__ == "__main__":

    print("AI PDF Assistant is ready!")

    while True:

        question = input("\nAsk a question (type exit to stop): ")

        if question.lower() == "exit":
            break

        ask_question(question)
