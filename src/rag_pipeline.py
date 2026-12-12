
from src.chatbot import get_ai_response


def answer_question(question, vector_store, document_id=None):

    retrieved_chunks = vector_store.search(
        query=question,
        n_results=5,
        document_id=document_id
    )

    if not retrieved_chunks:
        return "No relevant information found in the documents."

    context = ""

    sources = []

    for chunk in retrieved_chunks:
        context += (
            f"\nSource: {chunk['source']}"
            f"\nPage: {chunk['page']}"
            f"\nContent: {chunk['text']}\n"
        )

        source = (chunk["source"], chunk["page"])

        if source not in sources:
            sources.append(source)

    prompt = f"""
You are a PDF question-answering assistant.

Answer using only the document content below.

If the answer is unavailable, say so.
Never invent information.
Use simple language.

DOCUMENT CONTENT:
{context}

QUESTION:
{question}

ANSWER:
"""

    response = get_ai_response(prompt)

    if not response:
        response = "Unable to generate an answer."

    response += "\n\n### Sources\n"

    for source, page in sources:
        response += f"- **{source}** — Page {page}\n"

    return response
