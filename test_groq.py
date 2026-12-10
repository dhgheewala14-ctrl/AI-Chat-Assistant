
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env")

client = Groq(api_key=api_key)

try:
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "user",
                "content": "Explain Generative AI in two sentences."
            }
        ],
        temperature=0.7,
        max_tokens=200
    )

    print("\nGroq API Test Successful!")
    print(response.choices[0].message.content)

except Exception as error:
    print("Groq API Test Failed:", error)
