
import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

def get_api_key(key_name):
    try:
        value = st.secrets.get(key_name)
        if value:
            return value
    except Exception:
        pass

    return os.getenv(key_name)


GROQ_API_KEY = get_api_key("GROQ_API_KEY")

groq_client = (
    Groq(api_key=GROQ_API_KEY)
    if GROQ_API_KEY else None
)


def get_ai_response(user_message, history=None):

    if not user_message.strip():
        return "Please enter a message."

    if not groq_client:
        return "Groq API key is missing."

    messages = [
        {"role": "system", "content": "You are a helpful AI assistant."}
    ]

    messages.extend(history or [])
    messages.append(
        {"role": "user", "content": user_message}
    )

    try:
        response = groq_client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )

        return response.choices[0].message.content

    except Exception as error:
        print("API Error:", error)

        if "429" in str(error):
            return "Groq API quota exceeded. Try again later."

        if "503" in str(error):
            return "AI service is temporarily unavailable."

        return f"API Error: {error}"
