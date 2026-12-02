from app.services.rag_service import (
    get_rag_response
)


def main():

    question = (
        "My employer has not paid "
        "my salary for two months. "
        "What should I do?"
    )


    print("\nQuestion:")

    print(question)


    print(
        "\nGenerating RAG response...\n"
    )


    result = get_rag_response(
        question
    )


    print("=" * 60)

    print(
        "LEGAL LENS RESPONSE"
    )

    print("=" * 60)

    print(
        result["answer"]
    )


    print("\n" + "=" * 60)

    print(
        "RETRIEVED SOURCES"
    )

    print("=" * 60)


    for index, document in enumerate(
        result["documents"],
        start=1
    ):

        print(
            f"\nSource {index}:"
        )

        print(
            document.metadata.get(
                "file_name"
            )
        )

        print(
            "Category:",
            document.metadata.get(
                "category"
            )
        )


if __name__ == "__main__":

    main()