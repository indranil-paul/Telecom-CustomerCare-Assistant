import sqlite3
from contextlib import closing
from typing import Any, Dict, List
from dotenv import load_dotenv

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

load_dotenv()

embedding_model = "sentence-transformers/all-MiniLM-L6-v2"

source_table_name = "tickets_repo"
sqlite_db_path = "../resources/telecom.db"
collection_name = "telecom_tickets"
chroma_persist_dir = "../rag_store"


def fetch_tickets_from_sqlite() -> List[Dict[str, Any]]:
    try:
        with closing(sqlite3.connect(sqlite_db_path)) as conn:
            conn.row_factory = sqlite3.Row
            with closing(conn.cursor()) as cursor:
                cursor.execute(f"SELECT * FROM {source_table_name} WHERE status = 'Resolved'")
                rows = [dict(row) for row in cursor.fetchall()]

        if not rows:
            raise ValueError(f"No records found in table '{source_table_name}'.")
        return rows
    except Exception:
        raise


def push_to_chroma(records: List[Dict[str, Any]], batch_size: int = 100) -> Chroma:
    """
    Converts ticket records into LangChain Documents, generates HuggingFace
    SentenceTransformer embeddings, and upserts them into ChromaDB in batches.
    """
    documents: List[Document] = []
    doc_ids: List[str] = []

    for row in records:
        page_content = (
            f"Category: {row['issue_category']}\n"
            f"Issue: {row['issue_in_short']}\n"
            f"Description: {row['issue_description']}\n"
            f"Resolution: {row['resolution']}"
        )
        metadata = {
            "ticket_id": str(row["ticket_id"]),
            "issue_category": str(row["issue_category"]),
            "status": str(row["status"]),
            "source": f"sqlite:{source_table_name}",
        }
        documents.append(Document(page_content=page_content, metadata=metadata))
        doc_ids.append(str(row["ticket_id"]))

    try:
        # Generate embeddings
        embeddings = HuggingFaceEmbeddings(model_name=embedding_model)

        # Store embeddings in vector db
        vector_store = Chroma.from_documents(
            documents=documents,
            embedding=embeddings,
            ids=doc_ids,
            collection_name=collection_name,
            persist_directory=chroma_persist_dir,
        )
    except Exception:
        raise
    
    print(f"Upserted {len(documents)} records into Chroma Vector DB at '{chroma_persist_dir}'.")
    return vector_store


def main() -> None:
    try:
        ticket_records = fetch_tickets_from_sqlite()
        print(f"Fetched {len(ticket_records)} records from {source_table_name} SQLite DB")

        _ = push_to_chroma(records=ticket_records)
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
