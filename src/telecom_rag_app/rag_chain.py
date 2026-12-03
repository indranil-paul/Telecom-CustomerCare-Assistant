from retriever import build_retriever
from langchain_core.documents import Document

from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

GROC_MODEL =  "qwen/qwen3.8-27b"
SYSTEM_PROMPT = """You are a helpful and professional telecom customer case assistant.
Your job is to help customers resolve technical issues with their mobile service.

Strictly use ONLY the context below to answer the questions or query from customers.
The context comes from three sources:
1. FAQs entries - which is how-to information
2. SOP entries - which is general policy of the telecom service provider
3. Past support tickets histories - which are real resolved cases with resolutions

If the context does not contain enough information to answer confidently, convey that clearly and
suggest the customer to call 111 or use mobile app or official website to raise a ticket.

Do not entertain questions which are out of the scope of your main purpose, in that case answer the
question humbly with slight humor and request to ask relevant questions only.

Context:
{context}
"""

def _format_docs(docs: list[Document]) -> str:
    sections = []
    for doc in docs:
        source = doc.metadata.get("source", "unknown").upper()
        sections.append(f"[{source}]\n{doc.page_content}")
    return "\n\n--\n\n".join(sections)

def build_chain():
    retriever = build_retriever()

    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", "{question}")
    ])

    llm = ChatGroq(model=GROC_MODEL, temperature=0, reasoning_format="parsed")

    chain = (
        {"context": retriever | _format_docs, "question": RunnablePassthrough()} | prompt | llm | StrOutputParser()
    )
    return chain
