
import streamlit as st
import chromadb
import ollama
from sentence_transformers import SentenceTransformer

# Page configuration
st.set_page_config(
    page_title="AI PDF Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI and Data Science Assistant")
st.write("Ask questions from your uploaded syllabus.")

# Load models and database
@st.cache_resource
def load_resources():

    model = SentenceTransformer("all-MiniLM-L6-v2")

    client = chromadb.PersistentClient(
        path="./chroma_db"
    )

    collection = client.get_collection(
        name="ai_data_science_documents"
    )

    return model, collection


model, collection = load_resources()

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message.get("sources"):
            st.caption("Source pages: " + ", ".join(
                map(str, message["sources"])
            ))

# User input
question = st.chat_input("Ask a question about your PDF...")

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):

        with st.spinner("Searching your document..."):

            embedding = model.encode(question).tolist()

            results = collection.query(
                query_embeddings=[embedding],
                n_results=3
            )

            documents = results["documents"][0]
            metadatas = results["metadatas"][0]

            context = ""

            for text, metadata in zip(documents, metadatas):
                context += (
                    f"\nPage {metadata['page']}:\n{text}\n"
                )

            response = ollama.chat(
                model="qwen2.5:1.5b",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "Answer only using the supplied document. "
                            "If the answer is not supported by the "
                            "context, say it is not found in the document. "
                            "Do not invent information."
                        )
                    },
                    {
                        "role": "user",
                        "content": (
                            f"Context:\n{context}\n"
                            f"Question: {question}"
                        )
                    }
                ]
            )

            answer = response["message"]["content"]

            sources = sorted(set(
                metadata["page"] for metadata in metadatas
            ))

            st.markdown(answer)
            st.caption(
                "Source pages: " + ", ".join(map(str, sources))
            )

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer,
        "sources": sources
    })
