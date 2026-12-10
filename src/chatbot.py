
import os
import time
from dotenv import load_dotenv
from google import genai
from groq import Groq

load_dotenv()

# Load API keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Initialize clients only when keys are available
gemini_client = (
    genai.Client(api_key=GEMINI_API_KEY)
    if GEMINI_API_KEY else None
)

groq_client = (
    Groq(api_key=GROQ_API_KEY)
    if GROQ_API_KEY else None
)



def get_ai_response(user_message, provider="Groq", history=None):

    if not user_message.strip():
        return "Please enter a message."

    messages = history or []

    try:
        if provider == "Groq":

            if not groq_client:
                return "Groq API key is missing."

            conversation = messages + [
                {"role": "user", "content": user_message}
            ]

            response = groq_client.chat.completions.create(
                model="openai/gpt-oss-20b",
                messages=conversation,
                temperature=0.7,
                max_tokens=500
            )

            return response.choices[0].message.content

        elif provider == "Gemini":

            if not gemini_client:
                return "Gemini API key is missing."

            conversation_text = "\n".join(
                f"{item['role']}: {item['content']}"
                for item in messages
            )

            prompt = (
                conversation_text +
                f"\nuser: {user_message}"
            )

            response = gemini_client.models.generate_content(
                model="gemini-3.8-flash",
                contents=prompt
            )

            return response.text or "No response received."

        else:
            return "Unsupported AI provider."

    except Exception as error:
        error_message = str(error)
        print("API Error:", error_message)

        if "429" in error_message:
            return "API quota exceeded. Please try again later."

        if "503" in error_message:
            return "AI service is temporarily unavailable."

        return f"API Error: {error_message}"



if __name__ == "__main__":
    question = "What is Generative AI?"

    print("You:", question)
    print("\nAI Assistant:", get_ai_response(question, "Groq"))
