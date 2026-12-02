from langchain_chroma import Chroma
from app.ai.embeddings import embeddings

VECTOR_DB_PATH = "chroma_db_new"
COLLECTION_NAME = "legallens_legal_knowledge"


def main():
    print("Opening new ChromaDB index...")

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=VECTOR_DB_PATH
    )

    count = vector_store._collection.count()
    print(f"Stored chunks: {count}")

    if count == 0:
        print("The new collection is empty.")
        return

    question = (
        "My employer has not paid my salary for two months. "
        "What should I do?"
    )

    print("\nTesting legal document retrieval...")

    results = vector_store.similarity_search_with_score(
        question,
        k=3
    )

    for index, (document, score) in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("File:", document.metadata.get("file_name", "Unknown"))
        print("Category:", document.metadata.get("category", "Unknown"))
        print("Distance:", round(score, 4))
        print("Content:", document.page_content[:500])


if __name__ == "__main__":
    main()