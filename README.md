# 📡 ApexCare AI — Telecom Customer Care RAG Assistant

**ApexCare AI** is a Retrieval-Augmented Generation (RAG) customer support assistant built for a fictional telecom provider (*ApexTel Communications*). It helps support agents and customers resolve technical, billing, provisioning, and international roaming issues by retrieving grounded context across three dedicated ChromaDB vector collections: **Technical SOPs**, **Customer FAQs**, and **500 Historical Support Tickets**.

---

## 🏗️ System Architecture

```text
User Query (Streamlit UI / CLI)
            │
            ▼
┌─────────────────────────────────────────────────────────┐
│               Multi-Collection Retriever                │
│         (HuggingFace all-MiniLM-L6-v2 Embeddings)       │
├───────────────────┬──────────────────┬──────────────────┤
│  telecom_tickets  │   telecom_sop    │   telecom_faqs   │
│  (500 Past Cases) │ (Technical SOPs) │   (Quick Q&As)   │
└─────────┬─────────┴────────┬─────────┴────────┬─────────┘
          └──────────────────┼──────────────────┘
                             ▼
              Merged & Formatted Context Docs
                             │
                             ▼
           Prompt Template (Strict Grounding)
                             │
                             ▼
           Groq LLM (qwen/qwen3.8-27b, temp=0)
                             │
                             ▼
              Streamed Response to User UI
```

---

## ✨ Key Features

* **Multi-Collection Retrieval:** Simultaneously searches across three ChromaDB collections (`telecom_tickets`, `telecom_sop`, `telecom_faqs`) and combines the top-$k$ relevant chunks.
* **Strict Context Grounding:** System prompts restrict the LLM to answer strictly using retrieved SOPs, FAQs, and resolved ticket histories to minimize hallucinations.
* **Real-Time Token Streaming:** Streams responses token-by-token in both the **Streamlit Web UI** (`app.py`) and the **Terminal CLI** (`main.py`).
* **Local Embeddings + Fast Inference:** Runs `sentence-transformers/all-MiniLM-L6-v2` locally for zero-cost embeddings and uses **Groq** (`qwen/qwen3.8-27b`) for low-latency generation.
* **Idempotent Data Ingestion:** Uses deterministic document IDs (`ticket_id` and filename/page/chunk keys) so re-running ingestion scripts updates existing vectors instead of creating duplicates.

---

## 📂 Project Structure

```text
Agentic-AI-Practice/
├── .env                                # API keys (GROQ_API_KEY, HF_TOKEN)
├── .gitignore
└── src/
    └── telecom_rag/
        ├── app.py                      # Streamlit web chat interface
        ├── main.py                     # Interactive CLI chatbot
        ├── rag_chain.py                # LCEL RAG pipeline (Prompt + Groq + Parser)
        ├── retriever.py                # Multi-collection ChromaDB retriever
        ├── rag_store/                  # Persistent ChromaDB store (chroma.sqlite3)
        ├── resources/                  # Source knowledge base files
        │   ├── telecom_technical_sop_guide.pdf
        │   ├── telecom_customer_faq.pdf
        │   ├── telecom_past_tickets_v2.xlsx
        │   └── telecom_support.db      # SQLite database of 500 historical tickets
        └── utility/                    # Ingestion & preprocessing scripts
            ├── ingest_faqs_sop.py      # PDF loader (pypdf) -> chunk -> ChromaDB
            └── ingest_tickets.py       # SQLite loader -> ChromaDB
```

---

## 📚 Knowledge Base & Data Schema

| Collection Name | Source File | Description | Chunking / Structure |
| :--- | :--- | :--- | :--- |
| **`telecom_sop`** | `telecom_technical_sop_guide.pdf` | Detailed Standard Operating Procedures (`SOP-MOB-001` through `SOP-BILL-006`) covering root causes, customer impact, troubleshooting steps, workarounds, and escalation POCs. | `chunk_size=800`, `chunk_overlap=150` |
| **`telecom_faqs`** | `telecom_customer_faq.pdf` | Straightforward customer-facing Q&As across SIMs, 5G data, Fiber Broadband, Billing, and International Roaming. | `chunk_size=400`, `chunk_overlap=50` |
| **`telecom_tickets`** | `telecom_support.db` / `telecom_past_tickets_v2.xlsx` | 500 historical support tickets across 8 telecom categories with proven remedies and resolution statuses. | 1 ticket = 1 Document (`ticket_id`, `issue_category`, `status` as metadata) |

### Tickets Table Schema (`telecom_support.db`)
* `ticket_id` — Unique ticket identifier (used as ChromaDB document ID)
* `issue_category` — Service domain (e.g., *Mobile Data & 5G*, *Fiber Broadband & Wi-Fi*, *Billing & Invoices*, *SIM & eSIM Provisioning*, *Voice & VoLTE*, *International Roaming*, *Number Porting (MNP)*, *Account & App Portal*)
* `issue_in_short` — Concise issue headline
* `issue_description` — Detailed symptom report
* `resolution` — Proven workaround or fix applied
* `status` — `Resolved`, `Closed`, `Escalated to L2`, `Pending Customer`, or `In Progress`

---

## 🛠️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Language** | Python 3.13 |
| **Orchestration** | LangChain (`langchain-core`, LCEL) |
| **LLM** | Groq (`qwen/qwen3.8-27b` via `langchain-groq`) |
| **Embeddings** | `sentence-transformers/all-MiniLM-L6-v2` (`langchain-huggingface`) |
| **Vector Database** | ChromaDB (`langchain-chroma`, `chromadb`) |
| **Document Parsing** | `pypdf` (PDFs), `sqlite3` (Historical Tickets) |
| **Frontend** | Streamlit (`app.py`) & Terminal CLI (`main.py`) |

---

## 🚀 Setup & Installation

### 1. Create and Activate a Virtual Environment
```bash
python3 -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows
```

### 2. Install Dependencies
```bash
pip install python-dotenv pypdf streamlit chromadb sentence-transformers \
    langchain-core langchain-chroma langchain-huggingface \
    langchain-groq langchain-text-splitters
```

> **Note:** `langchain-community` is intentionally excluded because it is deprecated; PDFs are parsed directly with `pypdf`.

### 3. Configure Environment Variables
Create a `.env` file in the repository root:

```env
GROQ_API_KEY=gsk_your_groq_api_key_here
HF_TOKEN=hf_your_huggingface_read_token_here   # Optional: prevents HF Hub rate-limit warnings
```

---

## 📥 Data Ingestion

Before launching the assistant, run your ingestion scripts to populate `src/telecom_rag/rag_store/`:

```bash
cd src/telecom_rag

# 1. Ingest SOP & FAQ PDFs into `telecom_sop` and `telecom_faqs`
python utility/ingest_faqs_sop.py

# 2. Ingest 500 SQLite ticket records into `telecom_tickets`
python utility/ingest_tickets.py
```

---

## 💬 Running the Assistant

Navigate to `src/telecom_rag/`:

### Option 1: Streamlit Web UI (Recommended)
```bash
streamlit run app.py
```
Features cached model/vector-store loading (`@st.cache_resource`), persistent session chat history, a **Clear Chat** button, and clickable sample questions in the sidebar.

### Option 2: Command-Line Interface (CLI)
```bash
python main.py
```
Type your question and press **Enter**. Type `quit`, `exit`, or `q` to close the session.

---

## 🧪 Sample Questions to Test

* *"Why are my Wi-Fi speeds much lower than my subscribed plan?"*
* *"My ONT router is showing a solid red LOS light and I have no internet."*
* *"My eSIM QR code scan is failing with an invalid code error."*
* *"I was charged twice on my monthly postpaid bill. How do I get a refund?"*
* *"I am travelling in Singapore and cannot receive bank OTP SMS."*
* *"My 5G data stopped working right after an OS update."*

---

## 🔧 Troubleshooting

| Issue | Cause | Fix |
| :--- | :--- | :--- |
| **Assistant says "context is empty"** | ChromaDB silently creates an empty database if `persist_directory` is resolved from the wrong working directory or if a collection name is misspelled. | Anchor the path in `retriever.py` using `Path(__file__).resolve().parent / "rag_store"` and verify collection counts on startup via `_collection.count()`. |
| **`Unauthenticated requests to HF Hub` warning** | Anonymous downloads from Hugging Face Hub are rate-limited. | Add a free Read token as `HF_TOKEN` in `.env` (or ignore once the model is cached locally). |
| **`langchain-community` DeprecationWarning** | Legacy `PyPDFLoader` import from `langchain_community`. | Use `pypdf.PdfReader` directly to construct `langchain_core.documents.Document` objects. |

---

## 🗺️ Roadmap & Future Enhancements

* **Metadata Filtering:** Filter `telecom_tickets` by `status in ["Resolved", "Closed"]` so the assistant only recommends verified remedies.
* **Agentic Routing (LangGraph):** Replace static multi-collection retrieval with a tool-calling agent that decides whether to query FAQs, SOPs, or Past Tickets dynamically.
* **Conversational Memory:** Add history-aware query reformulation for multi-turn follow-up questions.
* **RAG Evaluation:** Benchmark retrieval recall and answer faithfulness using RAGAS or LangSmith.