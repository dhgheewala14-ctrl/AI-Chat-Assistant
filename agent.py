
import json
import os

from groq import Groq
from dotenv import load_dotenv


# =====================================
# 1. GROQ CONFIGURATION
# =====================================

load_dotenv()

MODEL = "openai/gpt-oss-120b"


def get_groq_client():
    """Initialize Groq client using the API key."""

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY not found. "
            "Please check your .env file."
        )

    return Groq(api_key=api_key)


# =====================================
# 2. PYTHON CALCULATOR TOOLS
# =====================================

def add_numbers(a, b):
    return a + b


def subtract_numbers(a, b):
    return a - b


def multiply_numbers(a, b):
    return a * b


def divide_numbers(a, b):
    if b == 0:
        return "Error: Cannot divide by zero."

    return a / b


# =====================================
# 3. AVAILABLE FUNCTIONS
# =====================================

available_functions = {
    "add_numbers": add_numbers,
    "subtract_numbers": subtract_numbers,
    "multiply_numbers": multiply_numbers,
    "divide_numbers": divide_numbers,
}


# =====================================
# 4. TOOL DEFINITIONS
# =====================================

def create_tool(name, description):

    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {
                        "type": "number",
                        "description": "First number"
                    },
                    "b": {
                        "type": "number",
                        "description": "Second number"
                    }
                },
                "required": ["a", "b"],
                "additionalProperties": False
            }
        }
    }


tools = [
    create_tool(
        "add_numbers",
        "Add two numbers."
    ),
    create_tool(
        "subtract_numbers",
        "Subtract b from a."
    ),
    create_tool(
        "multiply_numbers",
        "Multiply two numbers."
    ),
    create_tool(
        "divide_numbers",
        "Divide a by b."
    )
]


# =====================================
# 5. SYSTEM PROMPT
# =====================================

SYSTEM_PROMPT = """
You are a helpful AI assistant with calculator tools.

Available tools:
- add_numbers
- subtract_numbers
- multiply_numbers
- divide_numbers

Instructions:

1. Remember previous conversation messages.
2. Use calculator tools whenever calculations are needed.
3. For multi-step calculations, use the result of one
   tool as input for the next tool.
4. Never invent calculation results.
5. Explain final answers clearly.
6. Do not claim a calculation was performed unless
   the appropriate tool was executed.
"""


# =====================================
# 6. MAIN AI AGENT
# =====================================

def run_agent(user_query, history=None):
    """
    Run the AI agent with Groq function calling.

    Parameters:
        user_query: User's current message.
        history: Previous conversation messages.

    Returns:
        answer: Final AI response.
        messages: Updated conversation history.
    """

    client = get_groq_client()

    # Copy existing conversation history
    messages = list(history) if history else []

    # Add system prompt if missing
    has_system_message = any(
        message.get("role") == "system"
        for message in messages
    )

    if not has_system_message:
        messages.insert(
            0,
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        )

    # Add current user message
    messages.append({
        "role": "user",
        "content": user_query
    })

    # Maximum tool-calling iterations
    MAX_STEPS = 10

    for step in range(MAX_STEPS):

        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
            tool_choice="auto",
            temperature=0
        )

        assistant_message = response.choices[0].message

        # Prepare assistant message
        assistant_entry = {
            "role": "assistant",
            "content": assistant_message.content
        }

        # Save tool calls if available
        if assistant_message.tool_calls:

            assistant_entry["tool_calls"] = [
                tool_call.model_dump(exclude_none=True)
                for tool_call in assistant_message.tool_calls
            ]

        messages.append(assistant_entry)

        # No more tools required
        if not assistant_message.tool_calls:

            answer = (
                assistant_message.content
                or "I couldn't generate a response."
            )

            return answer, messages

        # =================================
        # 7. EXECUTE REQUESTED TOOLS
        # =================================

        for tool_call in assistant_message.tool_calls:

            function_name = tool_call.function.name

            try:

                # Read tool arguments
                function_args = json.loads(
                    tool_call.function.arguments
                )

                # Find Python function
                function_to_call = available_functions.get(
                    function_name
                )

                if function_to_call is None:

                    result = (
                        f"Error: Unknown function "
                        f"{function_name}"
                    )

                else:

                    result = function_to_call(
                        **function_args
                    )

            except (
                ValueError,
                TypeError,
                json.JSONDecodeError
            ) as error:

                result = f"Tool execution error: {error}"

            # Display tool execution
            print("Tool selected:", function_name)
            print("Tool result:", result)

            # Send result back to Groq
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": str(result)
            })

    # Maximum tool steps reached
    return (
        "Maximum tool-calling steps reached.",
        messages
    )


# =====================================
# 8. STANDALONE TEST
# =====================================

if __name__ == "__main__":

    print("AI Agent Started!")

    history = []

    while True:

        question = input("\nYou: ").strip()

        if question.lower() in ["exit", "quit"]:

            print("Agent stopped.")
            break

        if not question:
            continue

        try:

            answer, history = run_agent(
                question,
                history=history
            )

            print("\nAI:", answer)

        except Exception as error:

            print("\nError:", error)
