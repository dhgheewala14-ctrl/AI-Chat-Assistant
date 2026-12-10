
import os
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

load_dotenv()


def get_api_key():
    try:
        key = st.secrets.get("GROQ_API_KEY")
        if key:
            return str(key).strip()
    except Exception:
        pass

    key = os.getenv("GROQ_API_KEY")
    return key.strip() if key else None


GROQ_API_KEY = get_api_key()

groq_client = (
    Groq(api_key=GROQ_API_KEY)
    if GROQ_API_KEY else None
)


def get_ai_response(user_message, history=None):

    if not user_message.strip():
        return "Please enter a message."

    if not groq_client:
        return "Groq API key is missing. Check your configuration."

    messages = [
        {
            "role": "system",
            "content": "You are a helpful AI assistant."
        }
    ]

    messages.extend(history or [])

    messages.append({
        "role": "user",
        "content": user_message
    })

    try:
        response = groq_client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )

        return response.choices[0].message.content or "No response received."

    except Exception as error:
        error_message = str(error)
        print("Groq API Error:", error_message)

        if "401" in error_message or "invalid_api_key" in error_message:
            return "Groq API key is invalid. Check your configuration."

        if "429" in error_message:
            return "Groq API quota exceeded. Please try again later."

        if "503" in error_message or "UNAVAILABLE" in error_message:
            return "Groq service is temporarily unavailable."

        return "Groq API request failed. Please check the application logs."


if __name__ == "__main__":
    question = "What is Generative AI?"

    print("You:", question)
    print("\nAI Assistant:", get_ai_response(question))
