import os
import shutil

from langchain_community.document_loaders import PyPDFLoader

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)

from langchain_chroma import Chroma

from app.ai.embeddings import embeddings


DATA_PATH = "data/legal_documents"

VECTOR_DB_PATH = "chroma_db"

COLLECTION_NAME = "legallens_legal_knowledge"


def clear_vector_database():

    if os.path.exists(VECTOR_DB_PATH):

        print(
            "\nRemoving old vector database..."
        )

        shutil.rmtree(
            VECTOR_DB_PATH
        )

        print(
            "Old vector database removed."
        )


def load_documents():

    documents = []


    for root, dirs, files in os.walk(
        DATA_PATH
    ):

        for file in files:

            if file.lower().endswith(
                ".pdf"
            ):

                file_path = os.path.join(
                    root,
                    file
                )

                print(
                    f"Loading: {file_path}"
                )


                try:

                    loader = PyPDFLoader(
                        file_path
                    )

                    loaded_docs = loader.load()


                    category = os.path.basename(
                        root
                    )


                    for doc in loaded_docs:

                        doc.metadata[
                            "category"
                        ] = category

                        doc.metadata[
                            "file_name"
                        ] = file

                        doc.metadata[
                            "source_path"
                        ] = file_path


                    documents.extend(
                        loaded_docs
                    )


                except Exception as error:

                    print(
                        f"Error loading "
                        f"{file}: {error}"
                    )


    return documents


def split_documents(documents):

    text_splitter = (
        RecursiveCharacterTextSplitter(

            chunk_size=1000,

            chunk_overlap=200

        )
    )


    chunks = text_splitter.split_documents(
        documents
    )


    return chunks


def create_vector_store(chunks):

    vector_store = Chroma.from_documents(

        documents=chunks,

        embedding=embeddings,

        collection_name=COLLECTION_NAME,

        persist_directory=VECTOR_DB_PATH

    )


    return vector_store


def main():

    print("\n================================")
    print("LEGAL LENS RAG INGESTION")
    print("================================")

    print("\nLoading legal documents...")
    documents = load_documents()

    print(f"\nDocuments loaded: {len(documents)}")

    if not documents:
        print("\nNo PDF documents found. Existing database preserved.")
        return

    print("\nSplitting documents...")
    chunks = split_documents(documents)

    print(f"Chunks created: {len(chunks)}")

    if not chunks:
        print("\nNo text chunks created. Existing database preserved.")
        return

    print("\nCreating embeddings and vector database...")

    # Build the new index in a temporary directory first.
    temp_path = "chroma_db_new"
    backup_path = "chroma_db_backup"

    if os.path.exists(temp_path):
        shutil.rmtree(temp_path)

    if os.path.exists(backup_path):
        print(
            f"\nA previous backup exists at {backup_path}. "
            "Please inspect it before running ingestion again."
        )
        return

    try:
        new_vector_store = Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            collection_name=COLLECTION_NAME,
            persist_directory=temp_path
        )

        # Release the temporary store before renaming its directory.
        del new_vector_store

        # Preserve the current database until the new one is built.
        if os.path.exists(VECTOR_DB_PATH):
            os.rename(VECTOR_DB_PATH, backup_path)

        try:
            os.rename(temp_path, VECTOR_DB_PATH)
        except Exception:
            # Restore the previous database if the swap fails.
            if os.path.exists(backup_path):
                os.rename(backup_path, VECTOR_DB_PATH)
            raise

        print("\n================================")
        print("RAG INGESTION COMPLETED!")
        print("================================")
        print(f"Total PDF pages: {len(documents)}")
        print(f"Total chunks: {len(chunks)}")
        print(f"Previous index backup: {backup_path}")

    except Exception as error:
        print(f"\nIngestion failed: {error}")
        print("Your previous database has been preserved if it existed.")
        raise

if __name__ == "__main__":

    main()