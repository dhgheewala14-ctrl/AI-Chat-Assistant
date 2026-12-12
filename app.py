
import streamlit as st
import hashlib

from src.chatbot import get_ai_response
from src.document_processor import process_pdf
from src.vector_store import VectorStore
from src.rag_pipeline import answer_question


st.set_page_config(
    page_title="AI Chat Assistant",
    page_icon="🤖"
)

st.title("🤖 AI Chat Assistant")
st.caption("Powered by Groq | Multi-PDF RAG + ChromaDB")


# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "vector_store" not in st.session_state:
    st.session_state.vector_store = VectorStore()

vector_store = st.session_state.vector_store


# Sidebar: Multiple PDF uploads
st.sidebar.header("📄 Upload Documents")

uploaded_files = st.sidebar.file_uploader(
    "Upload multiple PDF files",
    type=["pdf"],
    accept_multiple_files=True
)


if st.sidebar.button(
    "Process PDFs",
    use_container_width=True
):

    if not uploaded_files:
        st.sidebar.warning("Please upload at least one PDF.")

    else:
        successful = 0

        for uploaded_file in uploaded_files:

            try:
                with st.spinner(
                    f"Processing {uploaded_file.name}..."
                ):

                    # Generate a unique, repeatable document ID
                    file_hash = hashlib.sha256(
                        uploaded_file.getvalue()
                    ).hexdigest()

                    document_id = file_hash

                    # Skip documents already indexed
                    existing_documents = (
                        vector_store.list_documents()
                    )

                    if document_id in existing_documents:
                        st.sidebar.info(
                            f"{uploaded_file.name} is already indexed."
                        )
                        continue

                    uploaded_file.seek(0)

                    chunks = process_pdf(
                        uploaded_file,
                        document_id
                    )

                    if not chunks:
                        st.sidebar.warning(
                            f"No readable text in {uploaded_file.name}."
                        )
                        continue

                    vector_store.add_documents(chunks)

                    print("\n========== PDF INDEXING CHECK ==========")

                    print("PDF name:", uploaded_file.name)

                    print("Document ID:", document_id)

                    print("Number of chunks:", len(chunks))

                    print("First chunk:", chunks[0] if chunks else "No chunks")

                    print("Indexed documents:", vector_store.list_documents())

                    print("========================================")

                    successful += 1

                    st.sidebar.success(
                        f"Processed {uploaded_file.name}: "
                        f"{len(chunks)} chunks."
                    )

            except Exception as error:
                st.sidebar.error(
                    f"Failed to process {uploaded_file.name}: {error}"
                )

        if successful:
            st.sidebar.success(
                f"Successfully indexed {successful} new PDF(s)."
            )


# List indexed documents
documents = vector_store.list_documents()

st.sidebar.divider()
st.sidebar.subheader("📚 Indexed Documents")

if documents:

    for document_id, document_name in documents.items():
        st.sidebar.write(f"📄 {document_name}")

    # Select a document for retrieval
    document_options = {
        "All Documents": None
    }

    for document_id, document_name in documents.items():

        label = f"{document_name} ({document_id[:8]})"
        document_options[label] = document_id

    selected_document = st.sidebar.selectbox(
        "Search within",
        options=list(document_options.keys())
    )

    selected_document_id = document_options[
        selected_document
    ]

    # Delete one selected document
    if selected_document_id:

        if st.sidebar.button(
            "Remove Selected PDF",
            use_container_width=True
        ):

            vector_store.delete_document(
                selected_document_id
            )

            st.rerun()

else:
    selected_document_id = None

    st.sidebar.info("No documents indexed yet.")


# Display chat history
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input
user_input = st.chat_input("Ask me anything...")


if user_input:

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            if documents:

                response = answer_question(
                    user_input,
                    vector_store,
                    document_id=selected_document_id
                )

            else:

                conversation_history = (
                    st.session_state.messages[:-1]
                )

                response = get_ai_response(
                    user_input,
                    history=conversation_history
                )

            st.markdown(response)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })


# Clear conversation
if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()
