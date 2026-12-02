from langchain_chroma import Chroma

from app.ai.embeddings import embeddings


VECTOR_DB_PATH = "chroma_db_new"

COLLECTION_NAME = "legallens_legal_knowledge"


def get_vector_store():

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=VECTOR_DB_PATH
    )

    return vector_store