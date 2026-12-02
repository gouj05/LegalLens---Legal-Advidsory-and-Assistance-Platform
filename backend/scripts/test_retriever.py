from app.ai.retriever import get_retriever


def main():

    print("\nInitializing retriever...")

    retriever = get_retriever()


    query = (
        "My employer has not paid "
        "my salary for two months"
    )


    print(f"\nQuery: {query}")

    print("\nSearching legal knowledge base...")


    results = retriever.invoke(query)


    print(
        f"\nRetrieved {len(results)} documents"
    )


    for index, document in enumerate(
        results,
        start=1
    ):

        print(
            f"\n{'=' * 50}"
        )

        print(
            f"RESULT {index}"
        )

        print(
            f"{'=' * 50}"
        )


        print("\nCONTENT:")

        print(
            document.page_content
        )


        print("\nMETADATA:")

        print(
            document.metadata
        )


if __name__ == "__main__":

    main()