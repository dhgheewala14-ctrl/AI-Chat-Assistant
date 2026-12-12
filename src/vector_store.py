
import chromadb
import uuid

from sentence_transformers import SentenceTransformer


class VectorStore:

    def __init__(self):
        self.embedding_model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        self.client = chromadb.PersistentClient(
            path="./chroma_db"
        )

        self.collection = self.client.get_or_create_collection(
            name="documents",
            metadata={"hnsw:space": "cosine"}
        )

    # ---------------------------------
    # ADD DOCUMENTS
    # ---------------------------------

    def add_documents(self, chunks):

        if not chunks:
            print("No chunks provided.")
            return

        documents = [
            chunk["text"] for chunk in chunks
        ]

        metadatas = [
            {
                "page": int(chunk["page"]),
                "document_id": str(chunk["document_id"]),
                "source": str(chunk["source"])
            }
            for chunk in chunks
        ]

        embeddings = self.embedding_model.encode(
            documents,
            normalize_embeddings=True
        ).tolist()

        ids = [
            str(uuid.uuid4()) for _ in documents
        ]

        self.collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        print(f"Successfully added {len(documents)} chunks.")

    # ---------------------------------
    # SEARCH DOCUMENTS
    # ---------------------------------

    def search(
        self,
        query,
        n_results=5,
        document_id=None,
        min_similarity=None
    ):

        if not query or not query.strip():
            return []

        where = None

        if document_id:
            where = {
                "document_id": str(document_id)
            }

            matching = self.collection.get(
                where=where
            )

            total_documents = len(matching["ids"])

        else:
            total_documents = self.collection.count()

        if total_documents == 0:
            print("Vector database is empty.")
            return []

        query_embedding = self.embedding_model.encode(
            [query],
            normalize_embeddings=True
        ).tolist()

        query_args = {
            "query_embeddings": query_embedding,
            "n_results": min(n_results, total_documents),
            "include": [
                "documents",
                "metadatas",
                "distances"
            ]
        }

        if where:
            query_args["where"] = where

        results = self.collection.query(**query_args)

        documents = results["documents"][0] or []
        metadatas = results["metadatas"][0] or []
        distances = results["distances"][0] or []

        retrieved_chunks = []

        print("\n========== VECTOR SEARCH DEBUG ==========")
        print("Query:", query)
        print("Selected document:", document_id)
        print("Retrieved documents:", len(documents))

        for document, metadata, distance in zip(
            documents,
            metadatas,
            distances
        ):

            similarity = 1 - distance

            print("\nSource:", metadata.get("source"))
            print("Page:", metadata.get("page"))
            print("Distance:", round(distance, 4))
            print("Similarity:", round(similarity, 4))
            print("Content:", document[:300])

            if (
                min_similarity is not None
                and similarity < min_similarity
            ):
                continue

            retrieved_chunks.append({
                "text": document,
                "page": metadata.get("page", "Unknown"),
                "source": metadata.get("source", "Unknown"),
                "document_id": metadata.get(
                    "document_id", "Unknown"
                ),
                "similarity": round(similarity, 4)
            })

        print("\nFinal retrieved chunks:", len(retrieved_chunks))
        print("========================================\n")

        return retrieved_chunks

    # ---------------------------------
    # LIST INDEXED DOCUMENTS
    # ---------------------------------

    def list_documents(self):

        total = self.collection.count()

        if total == 0:
            return {}

        results = self.collection.get(
            limit=total,
            include=["metadatas"]
        )

        documents = {}

        for metadata in results["metadatas"]:

            document_id = metadata.get("document_id")
            source = metadata.get("source")

            if document_id and source:
                documents[document_id] = source

        return documents

    # ---------------------------------
    # DELETE DOCUMENT
    # ---------------------------------

    def delete_document(self, document_id):

        try:

            results = self.collection.get(
                where={
                    "document_id": str(document_id)
                }
            )

            ids_to_delete = results.get("ids", [])

            if not ids_to_delete:
                print(
                    f"No chunks found for document: {document_id}"
                )
                return False

            self.collection.delete(
                ids=ids_to_delete
            )

            print(
                f"Successfully deleted document: {document_id} "
                f"({len(ids_to_delete)} chunks)"
            )

            return True

        except Exception as error:

            print(f"Document deletion failed: {error}")
            raise
