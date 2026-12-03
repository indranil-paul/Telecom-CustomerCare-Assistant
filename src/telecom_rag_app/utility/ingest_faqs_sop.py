from pathlib import Path
from typing import List
from dotenv import load_dotenv

from langchain_chroma import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

embedding_model = "sentence-transformers/all-MiniLM-L6-v2"

chunk_size = 500
chunk_overlap = 100
faq_collection_name = "telecom_faqs"
sop_collection_name = "telecom_sop"
chroma_persist_dir = "../rag_store"
faq_pdf_path = "../resources/FAQ.pdf"
sop_pdf_path = "../resources/Telecom_SOP.pdf"


def load_and_chunk_pdf(pdf_path: str) -> List[Document]:
    """
    Loads a PDF file page-by-page and splits it into overlapping text chunks.
    """
    loader = PyPDFLoader(pdf_path)
    pages = loader.load()

    if not pages:
        raise ValueError(f"No content extracted from '{pdf_path}'.")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = text_splitter.split_documents(pages)

    # Enrich metadata with clean filename and chunk index
    filename = Path(pdf_path).name
    for idx, chunk in enumerate(chunks):
        chunk.metadata["source_file"] = filename
        chunk.metadata["chunk_index"] = idx

    print(f"Loaded '{filename}' ({len(pages)} pages) -> {len(chunks)} chunks.")
    return chunks

def push_chunks_to_chroma(chunks: List[Document], collection_name: str) -> Chroma:
    """
    Generates HuggingFace SentenceTransformer embeddings for PDF chunks
    and stores them in a persistent ChromaDB collection.
    """
    embeddings = HuggingFaceEmbeddings(model_name=embedding_model)

    # Deterministic IDs prevent duplicate chunks if you re-run the script
    chunk_ids = [
        f"{chunk.metadata['source_file']}_p{chunk.metadata.get('page', 0)}_c{chunk.metadata['chunk_index']}"
        for chunk in chunks
    ]

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        ids=chunk_ids,
        collection_name=collection_name,
        persist_directory=chroma_persist_dir,
    )

    print(f"Stored {len(chunks)} chunks in collection '{collection_name}' at '{chroma_persist_dir}'.")
    return vector_store


def main() -> None:
    faq_pdf_chunks = load_and_chunk_pdf(pdf_path=faq_pdf_path)
    sop_pdf_chunks = load_and_chunk_pdf(pdf_path=sop_pdf_path)

    _ = push_chunks_to_chroma(chunks=faq_pdf_chunks, collection_name=faq_collection_name)
    _ = push_chunks_to_chroma(chunks=sop_pdf_chunks, collection_name=sop_collection_name)


if __name__ == "__main__":
    main()
