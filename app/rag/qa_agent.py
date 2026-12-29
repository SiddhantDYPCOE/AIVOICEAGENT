
from pydantic import BaseModel, Field

from app.core.llm import get_llm
from app.rag.retriever import retrieve_documents


class RAGResponse(BaseModel):
    answerable: bool = Field(
        description="Whether the provided context contains enough information to answer."
    )

    answer: str = Field(
        description="A concise answer based only on the provided context. Empty if unanswerable."
    )

    reason: str = Field(
        description="Brief explanation if the question cannot be answered."
    )


def rag_agent(question: str) -> dict:

    documents = retrieve_documents(question)

    if not documents:
        return {
            "answerable": False,
            "answer": None,
            "human_handoff": True,
            "reason": "No relevant information was found in the knowledge base."
        }

    context = "\n\n".join(
        document.page_content for document in documents
    )

    llm = get_llm()

    structured_llm = llm.with_structured_output(RAGResponse)

    prompt = f"""
    You are a customer support assistant for a home appliance repair company.

    Answer the customer's question using ONLY the provided context.

    Rules:
    1. Do not use outside knowledge.
    2. Do not invent prices or policies.
    3. If the context does not contain the answer, set answerable to false.
    4. If unanswerable, leave answer empty and explain why.
    5. Keep the answer short and clear.

    KNOWLEDGE BASE:
    {context}

    CUSTOMER QUESTION:
    {question}
    """

    try:
        response = structured_llm.invoke(prompt)

        if not response.answerable:
            return {
                "answerable": False,
                "answer": None,
                "human_handoff": True,
                "reason": response.reason
            }

        return {
            "answerable": True,
            "answer": response.answer,
            "human_handoff": False,
            "reason": None
        }

    except Exception as error:
        return {
            "answerable": False,
            "answer": None,
            "human_handoff": True,
            "reason": f"RAG processing failed: {str(error)}"
        }
