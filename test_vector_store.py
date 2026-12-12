
from src.vector_store import VectorStore

store = VectorStore()

chunks = [
    "Python is a programming language.",
    "Machine learning allows computers to learn from data.",
    "RAG combines retrieval with AI generation."
]

store.add_documents(chunks)

results = store.search("What is Python?")

print("\nSearch Results:")

for document in results["documents"][0]:
    print("-", document)