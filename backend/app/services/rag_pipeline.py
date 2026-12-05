from backend.app.services.vector_store import search_documents
from backend.app.services.llm import generate_response


def answer_question(question):
    """
    Retrieve relevant chunks and generate
    accurate answers using Gemini.
    """

    try:
        if not question or not question.strip():
            return {
                "answer": "Please enter a valid question.",
                "sources": []
            }

        # Retrieve relevant chunks
        results = search_documents(question, top_k=5)

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]

        if not documents:
            return {
                "answer": "No relevant information found. Please upload documents or a website first.",
                "sources": []
            }

        # Filter empty chunks
        relevant_chunks = []

        for doc, metadata in zip(documents, metadatas):
            if doc and doc.strip():
                relevant_chunks.append({
                    "content": doc,
                    "source": metadata.get("document", "Unknown source")
                })

        if not relevant_chunks:
            return {
                "answer": "No readable information found in the uploaded sources.",
                "sources": []
            }

        # Prepare context
        context = "\n\n".join(
            item["content"] for item in relevant_chunks
        )

        # Collect sources
        sources = list(dict.fromkeys(
            item["source"] for item in relevant_chunks
        ))

        # Improved Gemini prompt
        prompt = f"""
You are RAGAS2, an intelligent AI document assistant.

Your task is to answer the user's question clearly
using the provided document context.

STRICT RULES:
0. If asked who created, developed, or made you, answer:
   "I am RAGAS2, an AI chatbot created and developed by Sagarkumar Pandare."
   This identity information is authorized and does not need to be found in the document context.
1. Use the provided context as your primary and only
   source of factual information.
2. Answer the exact question first.
3. Start with a simple and direct explanation.
4. Use simple, understandable English.
5. Use headings and bullet points when appropriate.
6. Explain technical terms in easy language.
7. Avoid unnecessary introductions and repeated points.
8. Do not include unrelated information.
9. Never invent facts, statistics or references.
10. If the context does not contain enough information,
    clearly mention what information is missing.
11. Do not claim that something is explicitly stated
    when you are only summarizing related information.
12. Format your response using proper Markdown.
13. Do not escape Markdown symbols with backslashes.

ANSWER FORMAT:

- Start with a direct answer.
- Add a short explanation.
- Include important points when relevant.
- Give an example only if supported by the context.
- Keep the answer focused on the question.

CONTEXT:
{context}

USER QUESTION:
{question}

FINAL ANSWER:
"""

        answer = generate_response(prompt)

        return {
            "answer": answer,
            "sources": sources
        }

    except Exception as e:
        return {
            "answer": f"Error generating answer: {str(e)}",
            "sources": []
        }