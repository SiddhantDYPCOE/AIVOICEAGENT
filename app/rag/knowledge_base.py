
from langchain_core.documents import Document


def get_knowledge_base_documents() -> list[Document]:

    documents = [

        # General FAQs
        Document(
            page_content=(
                "Customers can confirm their repair appointment "
                "by responding with 1 during the automated call."
            ),
            metadata={"category": "appointment"}
        ),

        Document(
            page_content=(
                "Customers can cancel their repair appointment "
                "by responding with 2 during the automated call."
            ),
            metadata={"category": "appointment"}
        ),

        Document(
            page_content=(
                "Customers can request rescheduling by responding "
                "with 3 during the automated call. An alternative "
                "slot is offered based on technician availability."
            ),
            metadata={"category": "appointment"}
        ),

        Document(
            page_content=(
                "Customers must provide their appliance problem, "
                "nearby landmark, and preferred appointment time "
                "when confirming or rescheduling a repair visit."
            ),
            metadata={"category": "appointment"}
        ),

        Document(
            page_content=(
                "If an appliance produces smoke, sparks, a burning "
                "smell, or signs of an electrical hazard, the case "
                "must be escalated to human support."
            ),
            metadata={"category": "safety"}
        ),

        Document(
            page_content=(
                "If a customer asks a question that is not covered "
                "by the available knowledge base, the system must "
                "not invent an answer. It must escalate the query "
                "to human support."
            ),
            metadata={"category": "support_policy"}
        ),

        Document(
            page_content=(
                "Customers who request no further calls must be "
                "marked as do not call. Further automated calling "
                "must be stopped."
            ),
            metadata={"category": "calling_policy"}
        ),

        # Mock pricing information for assignment demonstration
        Document(
            page_content=(
                "Mock pricing list: Basic refrigerator inspection "
                "costs INR 299. This is a demonstration price."
            ),
            metadata={"category": "pricing"}
        ),

        Document(
            page_content=(
                "Mock pricing list: Basic washing machine inspection "
                "costs INR 249. This is a demonstration price."
            ),
            metadata={"category": "pricing"}
        ),

        Document(
            page_content=(
                "Mock pricing list: Basic air conditioner inspection "
                "costs INR 349. This is a demonstration price."
            ),
            metadata={"category": "pricing"}
        ),

    ]

    return documents
