
import streamlit as st
from src.chatbot import get_ai_response

st.set_page_config(
    page_title="AI Chat Assistant",
    page_icon="🤖"
)

st.title("🤖 AI Chat Assistant")
st.caption("Powered by Groq")

# Provider selection
provider = st.sidebar.selectbox(
    "Choose AI Provider",
    ["Groq", "Gemini"]
)

st.sidebar.write(f"Selected provider: {provider}")

# Conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User input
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
            history = st.session_state.messages[:-1]
            response = get_ai_response(
    user_input,
    history=st.session_state.messages[:-1]
)
            st.markdown(response)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })

if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()