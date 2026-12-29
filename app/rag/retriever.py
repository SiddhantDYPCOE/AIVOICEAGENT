
import re

from rank_bm25 import BM25Okapi
from langchain_core.documents import Document

from app.rag.knowledge_base import get_knowledge_base_documents


STOP_WORDS = {
    "the", "is", "a", "an", "of", "to", "for",
    "what", "how", "much", "does", "do", "can",
    "i", "we", "you", "my", "your", "it",
    "and", "or", "in", "on", "with", "please"
}


def tokenize(text: str) -> list[str]:
    words = re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())

    return [
        word for word in words
        if word not in STOP_WORDS
    ]


documents = get_knowledge_base_documents()

tokenized_documents = [
    tokenize(document.page_content)
    for document in documents
]

bm25 = BM25Okapi(tokenized_documents)


def retrieve_documents(
    query: str,
    top_k: int = 3
) -> list[Document]:

    query_tokens = tokenize(query)

    if not query_tokens:
        return []

    scores = bm25.get_scores(query_tokens)

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda index: scores[index],
        reverse=True
    )

    results = []

    for index in ranked_indices:

        document_tokens = set(tokenized_documents[index])

        overlap = set(query_tokens).intersection(document_tokens)

        # Ignore documents without meaningful keyword overlap.
        if not overlap:
            continue

        # Require at least two matching keywords,
        # unless the query contains only one meaningful keyword.
        minimum_overlap = min(2, len(set(query_tokens)))

        if len(overlap) < minimum_overlap:
            continue

        results.append(documents[index])

        if len(results) >= top_k:
            break

    return results
