
from src.vector_store import VectorStore
from src.rag_pipeline import answer_question

def main():
    store = VectorStore()

    chunks = [
        {
            "text": "Python is a popular programming language.",
            "page": 1,
            "document_id": "rag_test",
            "source": "Test.pdf"
        },
        {
            "text": "Machine learning is a subset of artificial intelligence.",
            "page": 2,
            "document_id": "rag_test",
            "source": "Test.pdf"
        },
        {
            "text": "RAG means Retrieval Augmented Generation.",
            "page": 3,
            "document_id": "rag_test",
            "source": "Test.pdf"
        }
    ]

    try:
        print("TEST 1: Adding documents")

        store.add_documents(chunks)

        print("TEST 2: Asking a question")

        answer = answer_question(
            "What is machine learning?",
            store,
            document_id="rag_test"
        )

        print("\nANSWER:")
        print(answer)

        print("\nRAG TEST PASSED!")

    finally:
        store.delete_document("rag_test")


if __name__ == "__main__":
    main()
