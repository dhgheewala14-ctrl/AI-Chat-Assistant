
from src.chatbot import get_ai_response


def answer_question(
    question,
    vector_store,
    document_id=None
):

    # ---------------------------------
    # STEP 1: RETRIEVE RELEVANT CHUNKS
    # ---------------------------------

    retrieved_chunks = vector_store.search(
        query=question,
        n_results=5,
        document_id=document_id,
        min_similarity=None
    )

    print("\n========== RAG DEBUG ==========")
    print("Question:", question)
    print("Retrieved chunks:", len(retrieved_chunks))

    if not retrieved_chunks:

        return (
            "I couldn't retrieve information from the "
            "selected PDF(s). Please check whether the "
            "document has been processed correctly."
        )

    # ---------------------------------
    # STEP 2: PREPARE DOCUMENT CONTEXT
    # ---------------------------------

    context_parts = []
    unique_sources = []

    for chunk in retrieved_chunks:

        text = chunk.get("text", "")
        source = chunk.get("source", "Unknown")
        page = chunk.get("page", "Unknown")

        context_parts.append(
            f"""
PDF SOURCE: {source}
PAGE NUMBER: {page}

DOCUMENT CONTENT:
{text}
"""
        )

        source_pair = (source, page)

        if source_pair not in unique_sources:
            unique_sources.append(source_pair)

    context = "\n\n---\n\n".join(context_parts)

    # ---------------------------------
    # STEP 3: CREATE GROQ PROMPT
    # ---------------------------------

    prompt = f"""
You are an intelligent PDF question-answering assistant.

Your task is to answer questions using ONLY the
information provided in the document context.

IMPORTANT RULES:

1. Use only the provided PDF content.
2. Never invent information.
3. If the answer is unavailable, clearly say so.
4. Explain answers in simple and understandable language.
5. Include all relevant details available in the context.
6. If the question asks about database design,
   explain every table found in the retrieved content.
7. Do not generate a separate Sources section.
   The application will add verified citations.

DOCUMENT CONTEXT:

{context}

USER QUESTION:

{question}

ANSWER:
"""

    # ---------------------------------
    # STEP 4: GENERATE RESPONSE
    # ---------------------------------

    response = get_ai_response(prompt)

    # ---------------------------------
    # STEP 5: ADD SOURCE CITATIONS
    # ---------------------------------

    source_text = "\n\n### 📚 Sources\n"

    for source, page in unique_sources:

        source_text += (
            f"- **{source}** — Page {page}\n"
        )

    # ---------------------------------
    # STEP 6: RETURN FINAL ANSWER
    # ---------------------------------

    print("RAG response generated successfully.")
    print("===============================\n")

    return response.strip() + source_text
