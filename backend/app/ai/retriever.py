from app.ai.vector_store import get_vector_store


def retrieve_documents(
    query: str,
    k: int = 4,
    score_threshold: float = 0.2
):

    vector_store = get_vector_store()

    results = vector_store.similarity_search_with_relevance_scores(
        query=query,
        k=k
    )

    relevant_documents = []

    for document, score in results:

        print(f"\nScore: {score:.4f}")

        print(
            f"Category: "
            f"{document.metadata.get('category')}"
        )

        if score >= score_threshold:

            relevant_documents.append(
                document
            )

    return relevant_documents