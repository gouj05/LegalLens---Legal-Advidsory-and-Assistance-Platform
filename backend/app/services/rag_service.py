from app.ai.retriever import retrieve_documents
from app.ai.llm import llm
from app.ai.prompts import LEGAL_RAG_PROMPT


def format_documents(documents):

    context_parts = []

    for index, document in enumerate(
        documents,
        start=1
    ):

        category = document.metadata.get(
            "category",
            "general"
        )

        file_name = document.metadata.get(
            "file_name",
            "unknown"
        )

        context_parts.append(
            f"""
SOURCE {index}

Category: {category}

File: {file_name}

Content:
{document.page_content}
"""
        )

    return "\n\n".join(context_parts)


def extract_response_text(response):

    content = response.content

    # Normal string response
    if isinstance(content, str):
        return content

    # Gemini structured/list response
    if isinstance(content, list):

        text_parts = []

        for item in content:

            if isinstance(item, dict):

                if item.get("type") == "text":

                    text_parts.append(
                        item.get("text", "")
                    )

        return "\n".join(text_parts)

    # Fallback
    return str(content)


def get_rag_response(question: str):

    # Retrieve relevant documents
    documents = retrieve_documents(
        question
    )

    # No relevant documents
    if not documents:

        return {
            "answer": (
                "I could not find enough relevant "
                "information in the current LegalLens "
                "knowledge base to provide a reliable "
                "general response. Please consider "
                "consulting a qualified legal professional."
            ),
            "documents": []
        }

    # Convert documents to context
    context = format_documents(
        documents
    )

    # Create prompt
    prompt = LEGAL_RAG_PROMPT.format(
        context=context,
        question=question
    )

    # Call Gemini
    response = llm.invoke(
        prompt
    )

    # Extract clean text
    answer = extract_response_text(
        response
    )

    return {
        "answer": answer,
        "documents": documents
    }