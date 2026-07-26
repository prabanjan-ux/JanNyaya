# ⚖️ JanNyaya — AI-Powered Legal Intelligence Platform

<p align="center">
  <strong>"Justice for Every Citizen"</strong><br/>
  <em>Democratizing legal document comprehension through Hybrid RAG, Knowledge Graphs, Multilingual NLU, and Entity Intelligence.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python" alt="Python" />
  <img src="https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react" alt="React" />
  <img src="https://img.shields.io/badge/Flask-3.0-000000?style=for-the-badge&logo=flask" alt="Flask" />
  <img src="https://img.shields.io/badge/Google%20Gemini-3.5%20Flash%20Lite-8E75B2?style=for-the-badge&logo=google" alt="Gemini" />
  <img src="https://img.shields.io/badge/FAISS-Dense%20Vector-008080?style=for-the-badge" alt="FAISS" />
  <img src="https://img.shields.io/badge/PaddleOCR-Multi--Format-FF6F00?style=for-the-badge" alt="PaddleOCR" />
</p>

---

## 📖 Table of Contents

- [Overview](#-overview)
- [System Architecture](#-system-architecture)
- [Core Features](#-core-features)
- [Deep Dive into Backend Services](#-deep-dive-into-backend-services)
  - [1. Preprocessing Engine](#1-preprocessing-engine)
  - [2. Simplification Service](#2-simplification-service)
  - [3. Intelligence & Extraction Pipeline](#3-intelligence--extraction-pipeline)
  - [4. Knowledge Graph & Timeline Engine](#4-knowledge-graph--timeline-engine)
  - [5. Hybrid RAG & Retrieval Engine](#5-hybrid-rag--retrieval-engine)
  - [6. Translation Service](#6-translation-service)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
  - [Prerequisites](#prerequisites)
  - [Backend Setup](#backend-setup)
  - [Frontend Setup](#frontend-setup)
- [Configuration & Environment Variables](#-configuration--environment-variables)
- [API Documentation](#-api-documentation)
- [Production Deployment & Security](#-production-deployment--security)
- [License](#-license)

---

## 🔍 Overview

**JanNyaya** (जनन्याय) is an enterprise-grade, end-to-end Legal AI Intelligence Platform designed to parse, simplify, structure, and query complex Indian legal documents—including court judgments, contracts, FIRs, deeds, acts, and statutes.

By bridging complex legalese and everyday language, JanNyaya empowers citizens, lawyers, paralegals, and legal researchers with:
- **Instant Plain-Language Simplifications** with zero loss of legal intent.
- **Automated Legal Glossaries** and actionable warning detection (OCR corruption, missing clauses).
- **Interactive Knowledge Graphs** mapping entities (Petitioners, Respondents, Judges, Courts) and semantic relationships.
- **Chronological Event Timelines** linked directly to legal evidence.
- **Precision Hybrid RAG Q&A** leveraging dense vector embeddings, sparse BM25 indexing, cross-encoder reranking, and grounded Gemini LLM responses.
- **Multilingual Support** across major Indian vernacular languages (Hindi, Tamil, Telugu, Kannada, Malayalam).

---

## 🏗️ System Architecture

```
                                    ┌─────────────────────────────────────────────────────────┐
                                    │                   JanNyaya Frontend                     │
                                    │    React 19 + Vite · Zustand · Framer Motion · Canvas   │
                                    └───────────────────────────┬─────────────────────────────┘
                                                                │ HTTP (REST APIs)
                                                                ▼
┌──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                                        JanNyaya Backend                                                      │
│                                                Flask 3 REST Server · Python 3.10+                                            │
│                                                                                                                              │
│  ┌───────────────────────┐   ┌───────────────────────┐   ┌───────────────────────┐   ┌────────────────────────────────────┐  │
│  │ 1. Preprocessing Engine│   │ 2. Intelligence Engine│   │ 3. Simplification     │   │ 4. Hybrid RAG Pipeline             │  │
│  │                       │   │                       │   │    Engine             │   │                                    │  │
│  │ • PyMuPDF / docx      │   │ • SpaCy NER           │   │                       │   │ • Dense: BAAI/bge-small-en-v1.5    │  │
│  │ • PaddleOCR Fallback  │──►│ • Regex Extractions   │──►│ • Chunk-level Gemini  │──►│   (FAISS IndexFlatIP - 384 dim)    │  │
│  │ • Text Sanitization   │   │   (Dates/Money/Acts)  │   │   Prompting           │   │ • Sparse: BM25 Okapi Index         │  │
│  │ • Hybrid Semantic     │   │ • LLM Relationship    │   │ • Legal Glossary      │   │ • Fusion: 60% Dense + 40% Sparse   │  │
│  │   Chunking            │   │   Triples Extractor   │   │ • Warning Detection   │   │ • Reranker: ms-marco-MiniLM-L-6-v2 │  │
│  │ • Context Enrichment  │   │ • Graph/Timeline Build│   │ • Term Deduplication  │   │ • LLM Answer: Gemini 3.5 Flash     │  │
│  └───────────────────────┘   └───────────────────────┘   └───────────────────────┘   └────────────────────────────────────┘  │
│                                                                                                                              │
│  ┌────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐  │
│  │ 5. Translation Service                                                                                                 │  │
│  │ • GoogleTranslator Chunked Pipeline (Hindi, Tamil, Telugu, Kannada, Malayalam)                                         │  │
│  └────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## ✨ Core Features

### 1. Document Ingestion & Advanced OCR
- Ingests **PDF, DOCX, TXT, PNG, JPG, JPEG, BMP, WEBP, TIFF** up to 20MB and 50 pages.
- Intelligent dual-layer extraction: Direct text stream extraction via PyMuPDF/python-docx with automated fallback to **PaddleOCR** (with OpenCV Gaussian Blur & Otsu thresholding) for scanned PDFs and images.

### 2. Multi-Signal Semantic Chunking
- Moves beyond naive fixed-character chunking using a tri-signal approach:
  1. **Legal Structural Heading Recognition** (Sections, Articles, Clauses, Orders, Schedules, Recitals).
  2. **Topic-Shift Cosine Distance Detection** tracking vocabulary drift across paragraphs.
  3. **Size Pressure Balancing** (~700 target words, max 1200 words) with sentence-aware boundary splits.

### 3. Legal Simplification & Term Extraction
- Translates legalese into plain English while preserving exact legal constraints, party names, dates, sections, and monetary figures.
- Generates an instant **Legal Glossary** with one-sentence plain English explanations.
- Audits documents for ambiguity, incomplete clauses, or OCR corruption, flagging them under **Warnings**.

### 4. Graph & Timeline Intelligence
- **NER & Role Classification**: Identifies Petitioners, Respondents, Judges, Witnesses, Courts, Landlords, Tenants, and Police Authorities via strict apposition and syntactic window scanning.
- **Semantic Relationship Triples**: Extracts `(Subject, Relation, Object)` tuples with exact text evidence using LLM verification.
- **Interactive Knowledge Graph**: Rendered in 2D Force-Directed Graph UI with filtering by entity and relationship type. Option to sync with **Neo4j** graph database.
- **Chronological Timeline**: Maps normalized dates to key legal events and participating entities.

### 5. Production Hybrid RAG Search
- Combined search using **Dense Vector Search (FAISS IndexFlatIP)** with `BAAI/bge-small-en-v1.5` embeddings and **Sparse Keyword Search (BM25)**.
- Weighted score fusion (60% Dense / 40% Sparse) with score normalization.
- **Cross-Encoder Reranking** (`cross-encoder/ms-marco-MiniLM-L-6-v2`) to re-order candidate chunks.
- Strict context-grounded response generation via Gemini 3.5 Flash Lite with zero hallucination enforcement.

### 6. Vernacular Multilingual Translation
- Translates simplified legal documents into **5 major Indian languages**: Hindi (`hi`), Tamil (`ta`), Telugu (`te`), Kannada (`kn`), and Malayalam (`ml`).
- Automatic text chunking (max 4,900 chars) with boundary alignment and exponential backoff retry.

---

## 🔬 Deep Dive into Backend Services

The backend architecture located under `backend/services/` is modularized into specialized domain engines:

```
backend/services/
├── preprocessing/       # Document extraction, cleaning, chunking, enrichment
├── simplification/      # Gemini-powered plain English simplification & glossaries
├── intelligence/        # NER, date/money/citation extractors, relationships, timeline, graph
├── retrieval/           # FAISS dense, BM25 sparse, hybrid fusion, reranker, RAG prompt
└── translation/         # Multilingual translation service
```

### 1. Preprocessing Engine (`backend/services/preprocessing`)
- **`extraction.py`**: Extracts text from heterogeneous documents. Features PDF page capping (50 pages max), high-DPI (300 DPI) page rendering for OCR when text streams are empty or missing, and DOCX inline image extraction.
- **`cleaning.py`**: Runs multi-stage text normalization:
  - NFKC Unicode normalization and smart quote/dash substitution.
  - Invisible character removal (`\u200b`, `\ufeff`, etc.).
  - Wrapped-line repair and hyphenated line-break joiner (`[A-Za-z]-\n[A-Za-z]`).
  - Header/footer artifact removal and OCR noise filtering (`1aw` ➔ `law`, `1egal` ➔ `legal`).
  - Computes detailed document statistics (word count, page count, OCR vs clean page ratio).
- **`chunking.py`**: Implements hybrid semantic chunking:
  - Header scoring incorporating structural keywords, numbered sections, and address/party exclusion rules.
  - Topic-shift scoring using TF vector cosine distance between adjacent paragraph blocks.
  - Automatic document title extraction from initial pages.
- **`chunk_enrichment.py`**: Enriches each chunk with metadata:
  - ISO language detection via `lingua`.
  - Defined term extraction (`"X" means...`).
  - Citation parsing (Sections, Articles, Rules, Clauses).
  - Legal role classification (Judge, Petitioner, Respondent, Witness, etc.) via apposition parsing and window context analysis.
  - YAKE keyword extraction and SpaCy NER tagging.

### 2. Simplification Service (`backend/services/simplification`)
- **`engine.py`**: Manages the complete simplification workflow for all document chunks.
- **`llm_service.py`**: Interface to Google Gemini for JSON-schema constrained simplification.
- **`prompts.py`**: Prompts instructing the model to preserve exact legal facts (dates, amounts, obligations) while rephrasing syntax for everyday citizens, extracting specialized terms into a structured glossary, and outputting warnings.
- **`merger.py`**: Aggregates chunk responses, deduplicating legal terms and consolidating warnings.

### 3. Intelligence & Extraction Pipeline (`backend/services/intelligence`)
- **Extractors (`intelligence/extractors/`)**:
  - `entity_extractor.py`: Combined SpaCy NER and regex.
  - `date_extractor.py`: Extracts and normalizes dates to ISO standard (`YYYY-MM-DD`).
  - `money_extractor.py`: Parses currency values (`₹`, `Rs`, `INR`, `$`, `USD`, `€`).
  - `citation_extractor.py`: Identifies statutory citations and act titles.
  - `case_number_extractor.py`: Parses court case numbers, Writ Petitions (`W.P.`), FIR numbers, and Appeal numbers.
- **Relationships (`intelligence/relationship/`)**:
  - Uses `RelationshipType` enums: `EMPLOYED_BY`, `SIGNED_AGREEMENT_WITH`, `REPRESENTED_BY`, `FILED_CASE_AGAINST`, `HEARD_BY`, `GOVERNED_BY`, `LOCATED_IN`, `OWNS`, `LEASED_TO`, etc.
  - Prompts Gemini to return validated JSON relationship triples containing confidence scores and verbatim supporting text evidence.

### 4. Knowledge Graph & Timeline Engine (`backend/services/intelligence/graph` & `timeline`)
- **Timeline Engine**: Groups extracted dates and relationships, sorting them chronologically to build a step-by-step audit of legal events.
- **Knowledge Graph Builder**: Maps extracted entities to graph nodes and semantic relationships to graph edges. Includes confidence scores and chunk provenance.
- **Neo4j Service (`neo4j_service.py` & `cypher.py`)**: Optional enterprise graph database sync for Cypher queries, graph analytics, and multi-document knowledge graphs.

### 5. Hybrid RAG & Retrieval Engine (`backend/services/retrieval`)
- **`embeddings.py`**: Generates normalized 384-dimensional dense vector embeddings using `BAAI/bge-small-en-v1.5` with batch processing.
- **`dense.py`**: FAISS `IndexFlatIP` vector index with disk persistence (`code.index` and `metadata.pkl`).
- **`sparse.py`**: BM25 Okapi sparse keyword index with unigram/bigram tokenization and pickle storage.
- **`hybrid.py`**: Merges vector search and BM25 search scores using min-max normalization:
  $$\text{Score} = (0.6 \times \text{Dense Score}) + (0.4 \times \text{Sparse Score})$$
- **`reranker.py`**: Cross-Encoder (`ms-marco-MiniLM-L-6-v2`) reranks the top 20 candidate chunks down to the top 5 most relevant passages.
- **`prompt_builder.py`**: Assembles a strict context prompt containing source metadata, chunk IDs, and strict anti-hallucination instructions.
- **`llm.py` & `retriever.py`**: Invokes Gemini (`models/gemini-3.5-flash-lite`) via thread-safe singleton pipeline.

### 6. Translation Service (`backend/services/translation`)
- **`translator.py`**: Multilingual translation via `GoogleTranslator` (`deep-translator`). Splits large text into safe paragraph-aware chunks ($\le 4900$ chars) and applies exponential retry backoff.

---

## 🛠️ Tech Stack

### Backend Technologies
| Component | Technology / Library | Description |
|---|---|---|
| Web Framework | **Flask 3.0** + **Flask-CORS** | Production WSGI application framework |
| Primary LLM | **Google Gemini** (`gemini-3.5-flash-lite`) | Document simplification, relationships & Q&A |
| RAG Framework | **LlamaIndex** + **Google GenAI SDK** | Structured prompt execution and complete pipeline |
| Dense Embeddings | `sentence-transformers` (`BAAI/bge-small-en-v1.5`) | 384-dimensional dense vector embeddings |
| Dense Vector DB | **FAISS** (`faiss-cpu`) | Inner Product (IP) similarity index |
| Sparse Search | **BM25** (`rank_bm25`) | Lexical keyword retrieval engine |
| Cross-Encoder Reranker | `cross-encoder/ms-marco-MiniLM-L-6-v2` | Deep learning passage reranker |
| OCR Engine | **PaddleOCR** + **PyMuPDF** (`fitz`) | High-accuracy OCR & PDF text extraction |
| Computer Vision | **OpenCV** + **Pillow** | Image preprocessing (Gaussian blur, Otsu thresholding) |
| NLP & NER | **SpaCy** (`en_core_web_sm`) + **YAKE** | Named entity recognition & keyword extraction |
| Language Identification | **Lingua** (`lingua-language-detector`) | Fast ISO language identification |
| Graph Storage | **Neo4j** (Optional Integration) | Enterprise Cypher graph storage & querying |
| Translation | **deep-translator** | Multilingual Google Translate API client |
| Validation & Config | **Pydantic v2** + **python-dotenv** | Data model schemas & environment handling |

### Frontend Technologies
| Component | Technology / Library | Description |
|---|---|---|
| Core Framework | **React 19** + **Vite 8** | Modern UI framework and build tooling |
| State Management | **Zustand 5** | Global store for documents, intelligence, and chat |
| Animation Engine | **Framer Motion 12** | Fluid UI transitions, tab switches, and loaders |
| Knowledge Graph UI | **react-force-graph-2d** | HTML5 Canvas interactive 2D graph renderer |
| Content Rendering | **react-markdown** | Markdown rendering for chat & summaries |
| HTTP Client | **Axios** | API requests with progress interceptors |
| Styling System | **Vanilla CSS Modules** | Scoped, zero-runtime CSS with modern variables |

---

## 📁 Project Structure

```
JanNyaya/
├── backend/
│   ├── app.py                          # Flask entry point & application factory
│   ├── requirements.txt                # Python dependencies
│   ├── .env.example                    # Environment key template
│   ├── routes/
│   │   ├── __init__.py                 # Route blueprint registration
│   │   ├── upload.py                   # POST /upload pipeline endpoint
│   │   ├── query.py                    # POST /query RAG endpoint
│   │   ├── translator.py               # POST /translate endpoint
│   │   └── health.py                   # GET /health health check endpoint
│   ├── services/
│   │   ├── preprocessing/              # Extraction, cleaning, chunking, enrichment
│   │   ├── simplification/             # Plain English simplification & glossaries
│   │   ├── intelligence/               # Extractors, relationships, timeline, graph
│   │   ├── retrieval/                  # Dense, sparse, hybrid, reranker, prompt builder
│   │   └── translation/                # Vernacular translation service
│   ├── storage/                        # Persistent FAISS index and BM25 pickle storage
│   └── uploads/                        # Temporary uploaded file storage
│
└── frontend/
    ├── index.html                      # HTML root template
    ├── vite.config.js                  # Vite configuration
    ├── package.json                    # Frontend dependencies & scripts
    └── src/
        ├── main.jsx                    # React application mount
        ├── App.jsx                     # Top-level layout container
        ├── api/                        # Axios API wrappers
        ├── store/                      # Zustand global state store (`useAppStore.js`)
        ├── hooks/                      # Custom hooks (`useUpload.js`, `useChat.js`)
        ├── pages/                      # Page components (`HomePage.jsx`)
        ├── components/
        │   ├── upload/                 # `UploadZone.jsx`, `ProcessingLoader.jsx`
        │   ├── document/               # `SummaryView.jsx`, `ChunkExplorer.jsx`
        │   ├── intelligence/           # `IntelligenceWorkspace.jsx`, `KnowledgeGraph.jsx`,
        │   │                           # `Timeline.jsx`, `EntityExplorer.jsx`, `RelationshipExplorer.jsx`,
        │   │                           # `LegalReferences.jsx`, `DocumentExplorer.jsx`, `AIInsights.jsx`
        │   ├── chat/                   # `ChatInterface.jsx`
        │   └── common/                 # `Header.jsx`, `TabBar.jsx`, `GlossaryPanel.jsx`,
        │                               # `SpeechButton.jsx`, `ErrorState.jsx`
        └── styles/                     # Global styles and theme design tokens
```

---

## 🚀 Getting Started

### Prerequisites

- **Python**: `3.10` or higher
- **Node.js**: `18.0` or higher (with `npm` v9+)
- **Google Gemini API Key**: [Obtain from Google AI Studio](https://aistudio.google.com/app/apikey)
- *(Optional)* **C++ Build Tools**: Required on Windows if compiling `faiss` or `paddleocr` C-extensions from source.

---

### Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create and activate a Python virtual environment**:
   ```bash
   # Linux / macOS
   python3 -m venv .venv
   source .venv/bin/activate

   # Windows (PowerShell)
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables**:
   ```bash
   cp .env.example .env
   ```
   Open `.env` and set your `GEMINI_API_KEY`:
   ```env
   GEMINI_API_KEY="AIzaSyYourActualGeminiApiKeyHere"
   ```

5. **Start the Flask backend server**:
   ```bash
   python app.py
   ```
   The Flask server will start at `http://localhost:5000` with hot reloading enabled.

---

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start the Vite development server**:
   ```bash
   npm run dev
   ```
   The frontend application will run at `http://localhost:5173`.

---

## ⚙️ Configuration & Environment Variables

Create `.env` in `backend/` with the following parameters:

```env
# Required: Google Gemini API Key
GEMINI_API_KEY="AIzaSy..."

# Optional: OpenRouter API Key (Alternative LLM backend)
OR_API_KEY="sk-or-v1-..."

# Optional: Neo4j Graph Database Integration
NEO4J_URI="bolt://localhost:7687"
NEO4J_USER="neo4j"
NEO4J_PASSWORD="password"
```

---

## 📡 API Documentation

### 1. `POST /upload`
Ingests a legal document, processes text, runs intelligence extractors, indexes chunks in FAISS & BM25, and returns structured data.

- **Request**: `multipart/form-data`
  - `file`: Document file (`.pdf`, `.docx`, `.txt`, `.png`, `.jpg`, etc., max 20MB).

- **Response `200 OK`**:
```json
{
  "success": true,
  "message": "Document processed successfully.",
  "document": {
    "file_name": "judgment_2023.pdf",
    "file_type": "pdf",
    "document_title": "State of Maharashtra v. Aniket Sharma",
    "legal_domain": "Criminal Law"
  },
  "content": {
    "simplified_text": "This case concerns an appeal filed regarding...",
    "legal_terms": [
      { "term": "Anticipatory Bail", "meaning": "Bail granted in apprehension of arrest." }
    ],
    "warnings": [],
    "chunks": [ { "chunk_id": "0", "text": "...", "word_count": 520 } ]
  },
  "statistics": { "total_pages": 4, "total_words": 1840, "ocr_pages": 1 },
  "index": { "pages": 4, "chunks": 4, "faiss_vectors": 4, "bm25_documents": 4 },
  "intelligence": { "entities": [], "dates": [], "money": [], "citations": [] },
  "relationships": { "relationships": [] },
  "timeline": { "events": [] },
  "graph": { "nodes": [], "edges": [] }
}
```

---

### 2. `POST /query`
Performs hybrid retrieval over the indexed document, reranks candidates, and returns a grounded answer.

- **Request**: `application/json`
```json
{
  "query": "What grounds were cited for denying bail?"
}
```

- **Response `200 OK`**:
```json
{
  "success": true,
  "question": "What grounds were cited for denying bail?",
  "answer": "Bail was denied primarily due to the risk of witness tampering under Section 439...",
  "sources": [
    {
      "chunk_id": "2",
      "reranker_score": 0.8942,
      "text": "..."
    }
  ],
  "retrieval": {
    "retrieved_chunks": 20,
    "reranked_chunks": 5
  }
}
```

---

### 3. `POST /translate`
Translates text into one of the supported Indian languages (`hi`, `ta`, `te`, `kn`, `ml`).

- **Request**: `application/json`
```json
{
  "text": "The appellant filed a writ petition under Article 226.",
  "language": "Hindi"
}
```

- **Response `200 OK`**:
```json
{
  "success": true,
  "translated_text": "अपीलकर्ता ने अनुच्छेद 226 के तहत रिट याचिका दायर की।"
}
```

---

### 4. `GET /health`
Returns the runtime status of all system components.

- **Response `200 OK`**:
```json
{
  "status": "healthy",
  "services": {
    "gemini": "connected",
    "faiss": "active",
    "bm25": "active"
  }
}
```

---

## 🔒 Production Deployment & Security

For deploying JanNyaya to production environments (AWS, GCP, Azure, or Kubernetes):

1. **WSGI Server**: Replace Flask's built-in development server with **Gunicorn** or **uWSGI**:
   ```bash
   gunicorn --workers 4 --bind 0.0.0.0:5000 "app:create_app()"
   ```
2. **CORS Restrictions**: Update CORS configuration in `backend/app.py` to allow specific production domain origins instead of `*`.
3. **Storage Persistence**: For multi-tenant setups, isolate FAISS indexes and uploads per session ID or tenant ID, or migrate FAISS vectors to a managed vector DB (e.g., Qdrant, Milvus, or Pinecone).
4. **Environment Secrets**: Inject API keys via secret managers (AWS Secrets Manager, GCP Secret Manager) rather than unencrypted `.env` files.

---

## 📜 License

Distributed under the MIT License. See [`LICENSE`](./LICENSE) for details.

---

<p align="center">
  <strong>JanNyaya Platform</strong> · Making Legal Knowledge Accessible to Every Citizen
  <br/>
  Designed & Built with Flask, React, Google Gemini, FAISS & PaddleOCR.
</p>
