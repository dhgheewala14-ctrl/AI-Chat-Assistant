import streamlit as st
import hashlib

from src.chatbot import get_ai_response
from src.document_processor import process_pdf
from src.vector_store import VectorStore
from src.rag_pipeline import answer_question
from agent import run_agent


# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="AI Chat Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------------------------------------------
# Beige 3D theme
# Force a consistent beige appearance even if the browser /
# Streamlit preference is set to dark mode.
# ---------------------------------------------------------
st.markdown(
    """
    <style>
    :root {
        color-scheme: light;
        --beige-bg: #eee2d1;
        --beige-panel: #f8f1e7;
        --beige-card: #fffaf2;
        --beige-border: #d7c2a8;
        --brown: #493525;
        --muted: #806b58;
        --accent: #a66b45;
        --accent-dark: #815033;
    }

    html, body, [data-testid="stApp"], .stApp {
        background:
            radial-gradient(ellipse at 15% 10%, rgba(255,255,255,.75), transparent 38%),
            radial-gradient(ellipse at 85% 85%, rgba(190,151,112,.20), transparent 42%),
            repeating-linear-gradient(
                0deg,
                rgba(120, 83, 48, .025) 0px,
                rgba(120, 83, 48, .025) 1px,
                transparent 1px,
                transparent 5px
            ),
            linear-gradient(135deg, #f4eadc 0%, #e9d9c5 48%, #f5ecdf 100%) !important;
        color: var(--brown) !important;
    }

    [data-testid="stHeader"] {
        background: rgba(244, 234, 220, .92) !important;
    }

    [data-testid="stToolbar"] {
        color: var(--brown) !important;
    }

    [data-testid="stAppViewContainer"] {
        background: transparent !important;
    }

    [data-testid="stMain"] {
        background: transparent !important;
    }

    .block-container {
        max-width: 1440px;
        padding-top: 2rem;
        padding-bottom: 7rem;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background:
            linear-gradient(160deg, #e5d2bb 0%, #d9c2a7 100%) !important;
        border-right: 1px solid #c9ae8e;
        box-shadow: 8px 0 28px rgba(77, 49, 26, .10);
    }

    [data-testid="stSidebar"] > div:first-child {
        background: transparent !important;
    }

    [data-testid="stSidebar"] * {
        color: var(--brown) !important;
    }

    /* Typography */
    h1, h2, h3, h4, p, label, li, span {
        color: var(--brown);
    }

    h1 {
        letter-spacing: -1px;
        font-weight: 800 !important;
    }

    /* Hero panel */
    .hero {
        position: relative;
        overflow: hidden;
        padding: 2rem 2.2rem;
        margin-bottom: 1.5rem;
        border: 1px solid rgba(180, 139, 100, .55);
        border-radius: 24px;
        color: #3f2b1d;
        background:
            radial-gradient(circle at 85% 15%, rgba(255,255,255,.42), transparent 28%),
            linear-gradient(120deg, #ead7bf 0%, #d8b99a 52%, #bd8968 100%);
        box-shadow:
            0 18px 35px rgba(91, 61, 35, .18),
            inset 0 2px 2px rgba(255,255,255,.65),
            inset 0 -5px 12px rgba(107, 68, 39, .10);
    }

    .hero h1 {
        color: #3f2b1d !important;
        margin: 0 0 .45rem 0;
        font-size: 2.35rem;
    }

    .hero p {
        color: #5f4734 !important;
        margin: 0;
        font-size: 1.05rem;
    }

    /* Reusable raised cards */
    .metric-card, .feature-card, .welcome-card, .section-card {
        background: linear-gradient(145deg, #fffaf3 0%, #f1e5d5 100%);
        border: 1px solid var(--beige-border);
        border-radius: 18px;
        box-shadow:
            0 10px 22px rgba(84, 57, 34, .10),
            inset 0 1px 0 rgba(255,255,255,.95),
            inset 0 -2px 5px rgba(130, 91, 55, .05);
        color: var(--brown);
    }

    .metric-card {
        min-height: 118px;
        padding: 1.1rem 1.25rem;
    }

    .metric-label {
        color: var(--muted);
        font-size: .9rem;
        font-weight: 600;
        margin-bottom: .45rem;
    }

    .metric-value {
        color: #493525;
        font-size: 1.9rem;
        font-weight: 750;
        line-height: 1.2;
    }

    .section-card {
        padding: 1.5rem 1.7rem;
        margin: 1.2rem 0 1.5rem 0;
    }

    .section-card h2 {
        margin: 0 0 .55rem 0;
        color: #493525 !important;
    }

    .section-card p {
        margin: 0;
        color: #806b58 !important;
    }

    .feature-card {
        min-height: 190px;
        padding: 1.25rem;
        transition: transform .18s ease, box-shadow .18s ease;
    }

    .feature-card:hover {
        transform: translateY(-4px);
        box-shadow:
            0 16px 28px rgba(84, 57, 34, .16),
            inset 0 1px 0 rgba(255,255,255,.95);
    }

    .feature-card h3 {
        color: #493525 !important;
        margin: 0 0 .7rem 0;
        font-size: 1.15rem;
    }

    .feature-card p {
        color: #806b58 !important;
        line-height: 1.55;
    }

    .feature-meta {
        color: #9a8068;
        font-size: .82rem;
        margin-top: 1rem;
    }

    .welcome-card {
        padding: 1.4rem 1.6rem;
        margin: .5rem 0 1rem 0;
    }

    .welcome-card h3 {
        color: #493525 !important;
        margin-top: 0;
    }

    .welcome-card p {
        color: #806b58 !important;
    }

    /* Inputs and select boxes */
    [data-testid="stSelectbox"] > div > div,
    [data-testid="stFileUploader"],
    [data-testid="stTextInput"] input,
    [data-testid="stChatInput"] {
        background: #fffaf3 !important;
        color: #493525 !important;
        border-color: #d7c2a8 !important;
        border-radius: 12px !important;
    }

    [data-testid="stFileUploader"] section {
        background: #f8f0e5 !important;
        border: 1px dashed #b99b7a !important;
        border-radius: 14px !important;
    }

    [data-testid="stFileUploader"] * {
        color: #493525 !important;
    }

    [data-testid="stChatInput"] textarea {
        color: #493525 !important;
        background: #fffaf3 !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #9a8068 !important;
    }

    /* Buttons */
    .stButton > button {
        color: #fffaf3 !important;
        background: linear-gradient(135deg, #a66b45, #815033) !important;
        border: 1px solid #815033 !important;
        border-radius: 12px !important;
        min-height: 2.65rem;
        font-weight: 650;
        box-shadow: 0 5px 12px rgba(91, 61, 35, .18);
        transition: transform .15s ease, box-shadow .15s ease;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 16px rgba(91, 61, 35, .23);
        background: linear-gradient(135deg, #b77a52, #8d5a38) !important;
        border-color: #815033 !important;
    }

    /* Chat message surfaces */
    [data-testid="stChatMessage"] {
        background: rgba(255, 250, 243, .88) !important;
        border: 1px solid #ddc9b1;
        border-radius: 16px;
        padding: 1rem;
        box-shadow: 0 5px 14px rgba(84, 57, 34, .07);
    }

    [data-testid="stChatMessage"] * {
        color: #493525;
    }

    /* Expanders and separators */
    [data-testid="stExpander"] {
        background: #fffaf3 !important;
        border: 1px solid #d7c2a8 !important;
        border-radius: 12px !important;
    }

    hr {
        border-color: rgba(139, 103, 69, .25) !important;
    }

    /* Keep the bottom chat composer beige, not dark */
    [data-testid="stBottom"] {
        background: linear-gradient(
            180deg,
            rgba(238, 226, 209, 0),
            rgba(238, 226, 209, .97) 28%
        ) !important;
    }

    [data-testid="stBottom"] > div {
        background: transparent !important;
    }

    /* Status text */
    [data-testid="stAlert"] {
        border-radius: 14px !important;
    }

    /*
       Beige overrides for Streamlit-native components.
       These selectors intentionally target the info alert,
       file-uploader button, and fixed chat composer shown in the UI.
    */

    /* Chat mode information box (st.info) */
    [data-testid="stAlert"],
    [data-testid="stAlert"][data-alert-type="info"],
    [data-testid="stAlertContainer"] {
        background: linear-gradient(145deg, #fff8ed 0%, #efe0cc 100%) !important;
        color: #493525 !important;
        border: 1px solid #d7bea0 !important;
        border-radius: 14px !important;
        box-shadow:
            0 8px 18px rgba(84, 57, 34, .10),
            inset 0 1px 0 rgba(255,255,255,.9) !important;
    }

    [data-testid="stAlert"] *,
    [data-testid="stAlertContainer"] * {
        color: #493525 !important;
    }

    /* PDF uploader drop zone and its native Upload button */
    [data-testid="stFileUploader"] section {
        background: linear-gradient(145deg, #fff8ed 0%, #f0e3d2 100%) !important;
        border: 1px dashed #b99b7a !important;
        border-radius: 14px !important;
        color: #493525 !important;
    }

    [data-testid="stFileUploader"] section *,
    [data-testid="stFileUploader"] small,
    [data-testid="stFileUploader"] label {
        color: #493525 !important;
    }

    [data-testid="stFileUploader"] button,
    [data-testid="stFileUploader"] button[kind],
    [data-testid="stFileUploader"] [data-testid="stBaseButton-secondary"] {
        background: linear-gradient(145deg, #fffaf3 0%, #ead8c2 100%) !important;
        color: #493525 !important;
        border: 1px solid #cdb394 !important;
        border-radius: 10px !important;
        box-shadow: 0 4px 9px rgba(84, 57, 34, .12) !important;
    }

    [data-testid="stFileUploader"] button:hover {
        background: linear-gradient(145deg, #f7ead9 0%, #e4cbb0 100%) !important;
        border-color: #a9825e !important;
        color: #3f2b1d !important;
    }

    /* Chat composer: one continuous beige search bar with no inner lines */
    [data-testid="stBottom"] [data-testid="stChatInput"],
    [data-testid="stChatInput"],
    [data-testid="stChatInput"] > div,
    [data-testid="stChatInput"] > div > div,
    [data-testid="stChatInput"] form,
    [data-testid="stChatInput"] form > div,
    [data-testid="stChatInput"] [data-baseweb="textarea"],
    [data-testid="stChatInput"] [data-baseweb="base-input"] {
        background: #eadbc8 !important;
        background-color: #eadbc8 !important;
        border: 0 !important;
        outline: 0 !important;
        box-shadow: none !important;
        border-radius: 14px !important;
    }

    [data-testid="stChatInput"]:focus-within,
    [data-testid="stChatInput"] form:focus-within,
    [data-testid="stChatInput"] [data-baseweb="textarea"]:focus-within,
    [data-testid="stChatInput"] [data-baseweb="base-input"]:focus-within {
        background: #eadbc8 !important;
        border: 0 !important;
        outline: 0 !important;
        box-shadow: none !important;
    }

    [data-testid="stChatInput"] textarea,
    [data-testid="stChatInput"] textarea:focus {
        background: #eadbc8 !important;
        background-color: #eadbc8 !important;
        color: #493525 !important;
        -webkit-text-fill-color: #493525 !important;
        border: 0 !important;
        outline: 0 !important;
        box-shadow: none !important;
        border-radius: 14px !important;
        caret-color: #815033 !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #92765d !important;
        -webkit-text-fill-color: #92765d !important;
        opacity: 1 !important;
    }

    [data-testid="stChatInput"] button,
    [data-testid="stChatInput"] button[kind],
    [data-testid="stChatInput"] [data-testid="stChatInputSubmitButton"] {
        background: #d7b99a !important;
        color: #493525 !important;
        border: 0 !important;
        outline: 0 !important;
        border-radius: 10px !important;
        box-shadow: none !important;
    }

    [data-testid="stChatInput"] button:hover {
        background: #cba580 !important;
        color: #3f2b1d !important;
    }

    /* Keep dark-mode browser preferences from recoloring native controls */
    [data-testid="stApp"],
    [data-testid="stAppViewContainer"],
    [data-testid="stBottom"] {
        color-scheme: light !important;
    }

    @media (max-width: 800px) {
        .block-container {
            padding: 1rem 1rem 6rem 1rem;
        }
        .hero {
            padding: 1.4rem;
        }
        .hero h1 {
            font-size: 1.8rem;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# App header
# ---------------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <h1>✨ AI Chat Assistant</h1>
        <p>An intelligent workspace for conversations, document Q&amp;A, and AI agents.</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# Session state
# ---------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

if "agent_history" not in st.session_state:
    st.session_state.agent_history = []

if "vector_store" not in st.session_state:
    st.session_state.vector_store = VectorStore()

vector_store = st.session_state.vector_store


# ---------------------------------------------------------
# Sidebar: app identity and chat settings
# ---------------------------------------------------------
with st.sidebar:
    st.markdown("## 🤖 AI Assistant")
    st.caption("Your personal AI workspace")
    st.divider()

    st.markdown("### ⚙️ Chat Settings")
    chat_mode = st.selectbox(
        "Choose Chat Mode",
        ["General Chat", "Ask PDFs", "AI Agent"],
    )

    mode_descriptions = {
        "General Chat": "💬 Chat with an AI assistant powered by Groq.",
        "Ask PDFs": "📚 Ask questions about your uploaded PDF documents.",
        "AI Agent": "🧠 Use tools and conversation memory to complete tasks.",
    }
    st.info(mode_descriptions[chat_mode])

    st.divider()
    st.markdown("### 📄 Document Management")

    uploaded_files = st.file_uploader(
        "Upload PDF documents",
        type=["pdf"],
        accept_multiple_files=True,
        help="You can upload multiple PDF files. Maximum 200MB per file.",
    )

    st.caption("Maximum 200MB per file • PDF")

    if st.button("⚡ Process PDFs", use_container_width=True):
        if not uploaded_files:
            st.warning("Please upload at least one PDF.")
        else:
            successful = 0
            existing_documents = vector_store.list_documents()

            for uploaded_file in uploaded_files:
                try:
                    with st.spinner(f"Processing {uploaded_file.name}..."):
                        file_hash = hashlib.sha256(
                            uploaded_file.getvalue()
                        ).hexdigest()
                        document_id = file_hash

                        if document_id in existing_documents:
                            st.info(f"{uploaded_file.name} is already indexed.")
                            continue

                        uploaded_file.seek(0)
                        chunks = process_pdf(uploaded_file, document_id)

                        if not chunks:
                            st.warning(
                                f"No readable text found in {uploaded_file.name}."
                            )
                            continue

                        vector_store.add_documents(chunks)
                        successful += 1
                        st.success(
                            f"Indexed {uploaded_file.name}: {len(chunks)} chunks."
                        )

                except Exception as error:
                    st.error(
                        f"Failed to process {uploaded_file.name}: {error}"
                    )

            if successful:
                st.success(f"Successfully indexed {successful} new PDF(s).")

    st.divider()
    st.markdown("### 📚 Indexed Documents")

    documents = vector_store.list_documents()

    if documents:
        for document_id, document_name in documents.items():
            st.write(f"📄 {document_name}")

        document_options = {"All Documents": None}
        for document_id, document_name in documents.items():
            label = f"{document_name} ({document_id[:8]})"
            document_options[label] = document_id

        selected_document = st.selectbox(
            "Search within",
            options=list(document_options.keys()),
        )
        selected_document_id = document_options[selected_document]

        if selected_document_id and st.button(
            "🗑️ Remove Selected PDF",
            use_container_width=True,
        ):
            vector_store.delete_document(selected_document_id)
            st.rerun()
    else:
        selected_document_id = None
        st.caption("No documents indexed yet.")

    st.divider()
    if st.button("🧹 Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.agent_history = []
        st.rerun()


# ---------------------------------------------------------
# Dashboard metrics
# ---------------------------------------------------------
documents = vector_store.list_documents()

metric1, metric2, metric3 = st.columns(3)

with metric1:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">💬 Current Chat Mode</div>
            <div class="metric-value">{chat_mode}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with metric2:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">📚 Indexed PDFs</div>
            <div class="metric-value">{len(documents)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with metric3:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">✉️ Chat Messages</div>
            <div class="metric-value">{len(st.session_state.messages)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------
# Current mode card
# ---------------------------------------------------------
mode_content = {
    "General Chat": (
        "💬",
        "General Chat",
        "Ask questions, explore ideas, learn new topics, and have a conversation.",
    ),
    "Ask PDFs": (
        "📚",
        "Ask PDFs",
        "Ask questions about your uploaded documents and get answers grounded in their content.",
    ),
    "AI Agent": (
        "🧠",
        "AI Agent",
        "Use tools and conversation memory to help complete tasks.",
    ),
}

mode_icon, mode_title, mode_description = mode_content[chat_mode]

st.markdown(
    f"""
    <div class="section-card">
        <h2>{mode_icon} &nbsp; {mode_title}</h2>
        <p>{mode_description}</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# Workspace feature cards
# ---------------------------------------------------------
st.markdown("## 🚀 Explore Your AI Workspace")

feature1, feature2, feature3 = st.columns(3)

with feature1:
    st.markdown(
        """
        <div class="feature-card">
            <h3>💬 General Chat</h3>
            <p>Get explanations, answers, and ideas through AI conversations.</p>
            <div class="feature-meta">Powered by Groq</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with feature2:
    st.markdown(
        f"""
        <div class="feature-card">
            <h3>📚 Ask PDFs</h3>
            <p>Upload documents and retrieve relevant information from them.</p>
            <div class="feature-meta">Multi-PDF RAG + ChromaDB</div>
            <strong>{len(documents)} document(s) indexed</strong>
        </div>
        """,
        unsafe_allow_html=True,
    )

with feature3:
    st.markdown(
        """
        <div class="feature-card">
            <h3>🧠 AI Agent</h3>
            <p>Use tools and conversation memory to help complete tasks.</p>
            <div class="feature-meta">Intelligent task assistance</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------
# Conversation
# ---------------------------------------------------------
st.markdown("## ☁️ Conversation")

if not st.session_state.messages:
    st.markdown(
        """
        <div class="welcome-card">
            <h3>👋 Welcome!</h3>
            <p>Start a conversation by typing a question below.</p>
            <p>Your AI assistant is ready to help.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ---------------------------------------------------------
# Chat input and routing
# ---------------------------------------------------------
user_input = st.chat_input("Ask me anything...")

if user_input:
    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                if chat_mode == "General Chat":
                    conversation_history = st.session_state.messages[:-1]
                    response = get_ai_response(
                        user_input,
                        history=conversation_history,
                    )

                elif chat_mode == "Ask PDFs":
                    if not documents:
                        response = (
                            "Please upload and process a PDF before "
                            "asking document questions."
                        )
                    else:
                        response = answer_question(
                            user_input,
                            vector_store,
                            document_id=selected_document_id,
                        )

                else:  # AI Agent
                    response, updated_history = run_agent(
                        user_input,
                        history=st.session_state.agent_history,
                    )
                    st.session_state.agent_history = updated_history

                st.markdown(response)

            except Exception as error:
                response = f"An error occurred: {error}"
                st.error(response)

    st.session_state.messages.append(
        {"role": "assistant", "content": response}
    )
    st.rerun()
