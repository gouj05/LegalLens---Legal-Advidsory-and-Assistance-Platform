from app.ai.embeddings import embeddings


def main():

    print(
        "\nTesting local embeddings..."
    )

    result = embeddings.embed_query(
        "My employer has not paid my salary."
    )

    print(
        "\nEmbedding created successfully!"
    )

    print(
        f"Vector dimensions: {len(result)}"
    )

    print(
        f"First 5 values: {result[:5]}"
    )


if __name__ == "__main__":

    main()