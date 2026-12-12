
from src.vector_store import VectorStore
from src.rag_pipeline import answer_question

# Initialize vector database
store = VectorStore()

# Add sample document information
chunks = [
    "Python is a popular programming language.",
    "Python is widely used in artificial intelligence.",
    "RAG stands for Retrieval-Augmented Generation.",
    "RAG retrieves relevant information before generating an answer.",
    "ChromaDB is a vector database used to store embeddings."
]

store.add_documents(chunks)

# Ask a question
question = "What is RAG?"

print("You:", question)

response = answer_question(question, store)

print("\nAI Assistant:", response)
