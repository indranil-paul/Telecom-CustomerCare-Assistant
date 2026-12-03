from dotenv import load_dotenv

from langchain_chroma import Chroma
from langchain_core.runnables import RunnableLambda
from langchain_huggingface import HuggingFaceEmbeddings

load_dotenv()

top_k = 3
ticket_collection_name = "telecom_tickets"
faq_collection_name = "telecom_faqs"
sop_collection_name = "telecom_sop"
chroma_persist_dir = "./rag_store"
embedding_model = "sentence-transformers/all-MiniLM-L6-v2"


def build_retriever() -> RunnableLambda:
    embeddings = HuggingFaceEmbeddings(model_name=embedding_model)

    faq_store = Chroma(
        collection_name=faq_collection_name,
        embedding_function=embeddings,
        persist_directory=chroma_persist_dir
    )
    sop_store = Chroma(
        collection_name=sop_collection_name,
        embedding_function=embeddings,
        persist_directory=chroma_persist_dir
    )
    ticket_store = Chroma(
        collection_name=ticket_collection_name,
        embedding_function=embeddings,
        persist_directory=chroma_persist_dir
    )

    tkt_retriever = ticket_store.as_retriever(search_kwargs={"k": top_k})
    sop_retriever = sop_store.as_retriever(search_kwargs={"k": top_k})
    faq_retriever = faq_store.as_retriever(search_kwargs={"k": top_k})

    def retrieve(query: str):
        query = query.strip()
        return (
            tkt_retriever.invoke(query) +
            sop_retriever.invoke(query) + 
            faq_retriever.invoke(query)
        )

    return RunnableLambda(retrieve)
