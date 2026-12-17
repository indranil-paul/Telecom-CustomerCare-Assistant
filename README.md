<p align="center">
  <img src="src/telecom_rag_app/assets/apex_logo.png" alt="ApexCare AI Logo" width="200" />
</p>

<h1 align="center">ApexCare AI — Telecom Customer Care RAG Assistant</h1>

<p align="center">
  <strong>A multi-collection Retrieval-Augmented Generation (RAG) customer support assistant for ApexTel Communications, retrieving grounded context across Technical SOPs, Customer FAQs, and Resolved Support Tickets.</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13-3776AB?style=flat&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/LangChain-LCEL-1C3C3C?style=flat" alt="LangChain LCEL" />
  <img src="https://img.shields.io/badge/ChromaDB-Multi--Collection-purple?style=flat" alt="ChromaDB" />
  <img src="https://img.shields.io/badge/Groq-Qwen3%20Streaming-F55036?style=flat" alt="Groq" />
  <img src="https://img.shields.io/badge/Streamlit-Web%20UI-FF4B4B?style=flat&logo=streamlit&logoColor=white" alt="Streamlit" />
</p>

---

## 🏗️ System Architecture

![ApexCare AI Detailed System Architecture](src/telecom_rag_app/assets/system_architecture.png)

<details>
<summary><strong>Deep-Dive Segment & Dependency Diagrams (Click to Expand)</strong></summary>

<br />

### 1. Offline Ingestion & Indexing Pipeline (`from_xl_to_db.py`, `ingest_tickets.py`, `ingest_faqs_sop.py`)
Converts Excel ticket exports into SQLite (`telecom.db`), filters resolved tickets, chunks `FAQ.pdf` and `Telecom_SOP.pdf`, and upserts 384-dim `all-MiniLM-L6-v2` embeddings into three isolated ChromaDB collections.

![Segment 1: Offline Ingestion & Indexing Pipeline](src/telecom_rag_app/assets/seg1_offline_injestion.png)

---

### 2. Multi-Collection Retrieval & LCEL RAG Engine (`retriever.py` & `rag_chain.py`)
Queries `telecom_tickets`, `telecom_sop`, and `telecom_faqs` (`k=3` each, up to 9 chunks), tags sources via `_format_docs()`, applies strict grounding rules in `SYSTEM_PROMPT`, and streams tokens from Groq (`qwen/qwen3.8-27b`).

![Segment 2: Multi-Collection Retrieval & LCEL RAG Engine](src/telecom_rag_app/assets/seg2_multi_retrieval_rag-engine.png)

---

### 3. Dual Streaming User Interfaces (`app.py` & `main.py`)
Serves live token-by-token responses through both a cached Streamlit web chat app (`@st.cache_resource`) and an interactive terminal CLI.

![Segment 3: Dual Streaming User Interfaces](src/telecom_rag_app/assets/seg3_dual_streaming_ui.png)

---

### 4. Module & Dependency Graph
Illustrates module dependencies across the offline ETL scripts, the LangChain LCEL retrieval engine, local storage (`telecom.db` & `rag_store/`), and both user interfaces.

![Module & Dependency Graph](src/telecom_rag_app/assets/dependency_diagram.png)

</details>

---

## ✨ Key Features

- **Multi-Collection Retrieval:** Queries three dedicated ChromaDB collections (`telecom_tickets`, `telecom_sop`, `telecom_faqs`) with `top_k=3` each and merges up to 9 balanced context chunks per query.
- **Strict Context Grounding:** System prompts enforce 6 response rules and 4 strict anti-hallucination restrictions—escalating to support (`111`, mobile app, or official website) when context is insufficient.
- **Real-Time Token Streaming:** Streams responses token-by-token in both the **Streamlit Web UI** (`app.py`) and the **Terminal CLI** (`main.py`).
- **Local Embeddings + Fast Inference:** Runs `sentence-transformers/all-MiniLM-L6-v2` locally for zero-cost 384-dim embeddings and uses **Groq** (`qwen/qwen3.8-27b`, `temperature=0.3`, `reasoning_format="parsed"`) for low-latency generation.
- **Idempotent Data Ingestion:** Uses deterministic document IDs (`ticket_id` and `{source_file}_p{page}_c{chunk_index}`) so re-running ingestion scripts upserts cleanly without duplicates.

---

## 📂 Project Structure

```text
.
├── .env                                       # API keys (GROQ_API_KEY, HF_TOKEN)
├── .gitignore
├── .python-version
├── pyproject.toml                             # Project dependencies & configuration
├── uv.lock                                    # Locked dependency graph (uv)
├── README.md
└── telecom_rag_app/
    ├── app.py                                 # Streamlit web chat interface (ApexCare)
    ├── main.py                                # Interactive CLI chatbot
    ├── rag_chain.py                           # LCEL RAG pipeline (Prompt + Groq + Parser)
    ├── retriever.py                           # Multi-collection ChromaDB retriever
    ├── assets/                                # Logo & architecture diagrams
    │   ├── apex_logo.png
    │   ├── system_architecture.png
    │   ├── seg1_offline_injection.png
    │   ├── seg2_multi_retrieval_rag-engine.png
    │   ├── seg3_dual_streaming_ui.png
    │   └── dependency_diagram.png
    ├── rag_store/                             # Persistent ChromaDB store (chroma.sqlite3)
    ├── resources/                             # Source knowledge base files
    │   ├── Telecom_SOP.pdf
    │   ├── FAQ.pdf
    │   ├── telecom_past_tickets_v2.xlsx
    │   └── telecom.db                         # SQLite database (table: tickets_repo)
    └── utility/                               # Offline ETL & vector ingestion scripts
        ├── from_xl_to_db.py                   # Excel (Tickets sheet) -> SQLite
        ├── ingest_faqs_sop.py                 # PDFs -> 500/100 chunks -> ChromaDB
        └── ingest_tickets.py                  # Resolved SQLite tickets -> ChromaDB
```

---

## 📚 Knowledge Base & Data Schema

| Collection Name | Source File | Description | Chunking / Structure |
| :--- | :--- | :--- | :--- |
| **`telecom_sop`** | `Telecom_SOP.pdf` | Detailed Standard Operating Procedures covering root causes, customer impact, troubleshooting steps, workarounds, and escalation POCs. | `chunk_size=500`, `chunk_overlap=100` |
| **`telecom_faqs`** | `FAQ.pdf` | Customer-facing Q&As across SIMs, 5G data, Fiber Broadband, Billing, and International Roaming. | `chunk_size=500`, `chunk_overlap=100` |
| **`telecom_tickets`** | `telecom.db` (`telecom_past_tickets_v2.xlsx`) | Historical resolved support tickets (`WHERE status = 'Resolved'`) with proven remedies. | 1 ticket = 1 Document (`ticket_id`, `issue_category`, `status`, `source` as metadata) |

### Tickets Table Schema (`telecom.db` → `tickets_repo`)
- `ticket_id` — Unique ticket identifier (used as ChromaDB document ID)
- `issue_category` — Service domain (e.g., *Mobile Data & 5G*, *Fiber Broadband & Wi-Fi*, *Billing & Invoices*, *SIM & eSIM Provisioning*, *Voice & VoLTE*, *International Roaming*, *Number Porting (MNP)*, *Account & App Portal*)
- `issue_in_short` — Concise issue headline
- `issue_description` — Detailed symptom report
- `resolution` — Proven workaround or fix applied
- `status` — Ticket lifecycle state (filtered to `Resolved` during vector ingestion)

---

## 🛠️ Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Language & Packaging** | Python 3.13, `uv` (`pyproject.toml` / `uv.lock`) |
| **Orchestration** | LangChain (`langchain-core`, LCEL) |
| **LLM** | Groq (`qwen/qwen3.8-27b` via `langchain-groq`, `temperature=0.3`) |
| **Embeddings** | `sentence-transformers/all-MiniLM-L6-v2` (`langchain-huggingface`) |
| **Vector Database** | ChromaDB (`langchain-chroma`, `chromadb`) |
| **Document Parsing & ETL** | `PyPDFLoader` (`pypdf`), `pandas`, `sqlite3` |
| **Frontend** | Streamlit (`app.py`) & Terminal CLI (`main.py`) |

---

## 🚀 Setup & Installation

### Option A: Using `uv` (Recommended)
```bash
uv sync
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows
```

### Option B: Using `pip`
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install python-dotenv pypdf pandas openpyxl streamlit chromadb sentence-transformers \
    langchain-core langchain-community langchain-chroma langchain-huggingface \
    langchain-groq langchain-text-splitters
```

### Configure Environment Variables
Create a `.env` file in the repository root:

```env
GROQ_API_KEY=gsk_your_groq_api_key_here
HF_TOKEN=hf_your_huggingface_read_token_here   # Optional: prevents HF Hub rate-limit warnings
```

---

## 📥 Data Ingestion

Because the utility scripts use relative paths (`../resources` and `../rag_store`), run them from `telecom_rag_app/utility/`:

```bash
cd telecom_rag_app/utility

# 1. Load Excel tickets into SQLite (resources/telecom.db)
python from_xl_to_db.py

# 2. Ingest FAQ & SOP PDFs into `telecom_faqs` and `telecom_sop`
python ingest_faqs_sop.py

# 3. Ingest Resolved SQLite tickets into `telecom_tickets`
python ingest_tickets.py
```

---

## 💬 Running the Assistant

Navigate to `telecom_rag_app/` (so `./rag_store` resolves cleanly):

### Option 1: Streamlit Web UI (Recommended)
```bash
cd telecom_rag_app
streamlit run app.py
```
Features cached model/vector-store loading (`@st.cache_resource`), persistent session chat history, a **Clear Chat** button, and clickable sample questions in the sidebar.

### Option 2: Command-Line Interface (CLI)
```bash
cd telecom_rag_app
python main.py
```
Type your question and press **Enter**. Type `quit` or `exit` to close the session.

---

## 🧪 Sample Questions to Test

- *"Why are Wi-Fi speeds much lower than my subscribed plan?"*
- *"My ONT router is showing a solid red LOS light."*
- *"eSIM QR code scan is failing with an invalid error."*
- *"I was charged twice on my monthly postpaid bill."*
- *"I am travelling in Singapore and cannot receive bank OTP SMS."*
- *"My 5G data stopped working right after an OS update."*

---

## 🔧 Troubleshooting

| Issue | Cause | Fix |
| :--- | :--- | :--- |
| **Assistant says context is empty** | ChromaDB silently creates an empty store if `persist_directory` (`./rag_store`) is resolved from the wrong working directory. | Run `app.py` / `main.py` from `telecom_rag_app/`, or anchor the path in `retriever.py` using `Path(__file__).resolve().parent / "rag_store"`. |
| **`Unauthenticated requests to HF Hub` warning** | Anonymous downloads from Hugging Face Hub are rate-limited. | Add a free Read token as `HF_TOKEN` in `.env` (or ignore once `all-MiniLM-L6-v2` is cached locally). |
| **`langchain-community` DeprecationWarning** | `PyPDFLoader` is imported from `langchain_community.document_loaders`. | Swap to `pypdf.PdfReader` directly to build `langchain_core.documents.Document` objects. |

---

## 🗺️ Roadmap & Future Enhancements

- **Absolute Path Resolution:** Anchor `rag_store` and `resources` paths using `pathlib.Path(__file__).resolve()` so scripts work from any working directory.
- **Runtime Metadata Filtering & Reranking:** Add dynamic filtering by `issue_category` and a cross-encoder reranker over the 9 merged chunks.
- **Agentic Routing (LangGraph):** Replace static multi-collection retrieval with a tool-calling agent that decides whether to query FAQs, SOPs, or Past Tickets dynamically.
- **Conversational Memory:** Add history-aware query reformulation for multi-turn follow-up questions.
- **RAG Evaluation:** Benchmark retrieval recall and answer faithfulness using RAGAS or LangSmith.