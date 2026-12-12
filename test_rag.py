from src.document_processor import split_text
from src.vector_store import VectorStore

store = VectorStore()

text = """
Python is a popular programming language.
It is used in artificial intelligence and web development.
Machine learning is a branch of artificial intelligence.
RAG stands for Retrieval-Augmented Generation.
RAG retrieves relevant information before generating an answer.
"""

chunks = split_text(text, chunk_size=30, overlap=5)

store.add_documents(chunks)

query = "What does RAG mean?"

results = store.search(query)

print("\nRetrieved Information:")

for result in results:
    print("-", result)