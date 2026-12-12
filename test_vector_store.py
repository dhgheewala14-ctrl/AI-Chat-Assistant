
from src.vector_store import VectorStore
import uuid


# Initialize vector store
store = VectorStore()

# Generate a unique ID for this test
document_id = "test_" + str(uuid.uuid4())

# Prepare sample PDF chunks
chunks = [
    {
        "text": "Artificial Intelligence enables computers "
                "to perform tasks that normally require "
                "human intelligence.",

        "page": 1,
        "document_id": document_id,
        "source": "Test_Document.pdf"
    },
    {
        "text": "Machine Learning is a subset of Artificial "
                "Intelligence that learns patterns from data.",

        "page": 2,
        "document_id": document_id,
        "source": "Test_Document.pdf"
    },
    {
        "text": "Deep Learning uses neural networks with "
                "multiple layers to learn complex patterns.",

        "page": 3,
        "document_id": document_id,
        "source": "Test_Document.pdf"
    }
]


try:

    # Test adding documents
    print("\nTEST 1: Adding documents")

    store.add_documents(chunks)

    print("Documents added successfully!")

    # Test searching documents
    print("\nTEST 2: Searching documents")

    results = store.search(
        query="What is machine learning?",
        n_results=3,
        document_id=document_id
    )

    print("Retrieved chunks:", len(results))

    for result in results:

        print("\nSource:", result["source"])
        print("Page:", result["page"])
        print("Similarity:", result["similarity"])
        print("Text:", result["text"])

    # Test listing documents
    print("\nTEST 3: Listing documents")

    documents = store.list_documents()

    print("Indexed documents:", documents)

    assert document_id in documents

    # Test successful retrieval
    assert len(results) > 0

    print("\nALL VECTOR STORE TESTS PASSED!")

finally:

    # Remove test data only
    store.delete_document(document_id)

    print("\nTest documents cleaned up.")

