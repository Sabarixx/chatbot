<div align="center">

  <!-- Animated Header Banner -->
  <a href="#-schoolgpt">
    <img src="./assets/header.svg" alt="SchoolGPT Banner" width="100%" />
  </a>

  <br/><br/>

  <!-- Dynamic Badges -->
  <p align="center">
    <a href="https://fastapi.tiangolo.com/"><img src="https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi" alt="FastAPI" /></a>
    <a href="https://groq.com/"><img src="https://img.shields.io/badge/Groq-LPU_Inference-f55036?style=for-the-badge&logo=fastapi&logoColor=white" alt="Groq" /></a>
    <a href="https://www.trychroma.com/"><img src="https://img.shields.io/badge/ChromaDB-Vector_Store-fc521f?style=for-the-badge&logo=chroma" alt="ChromaDB" /></a>
    <a href="https://www.sbert.net/"><img src="https://img.shields.io/badge/HuggingFace-all--MiniLM--L6--v2-yellow?style=for-the-badge&logo=huggingface&logoColor=black" alt="Sentence Transformers" /></a>
    <a href="https://python.org/"><img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+" /></a>
  </p>

  <p align="center">
    <img src="https://img.shields.io/badge/PRs-Welcome-brightgreen.svg?style=flat-square" alt="PRs Welcome" />
    <img src="https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square" alt="License" />
    <img src="https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-blueviolet?style=flat-square" alt="Platform" />
    <img src="https://img.shields.io/badge/Status-Active%20Production-success?style=flat-square" alt="Status" />
  </p>

  <p align="center">
    <b>Empowering schools with dual-engine AI: Instant NCERT textbook reasoning + intelligent student & institutional data analytics.</b>
  </p>

  <p align="center">
    <a href="#-quickstart">Quickstart</a> •
    <a href="#-system-architecture">Architecture</a> •
    <a href="#-key-features">Key Features</a> •
    <a href="#-api-reference">API Reference</a> •
    <a href="#-roadmap--metrics">Metrics</a> •
    <a href="#-contributing">Contributing</a>
  </p>

</div>

---

## 📑 Table of Contents

- [✨ Project Overview](#-project-overview)
- [🌟 Key Features](#-key-features)
- [🏗️ System Architecture](#-system-architecture)
- [📊 Repository Metrics & Completion](#-repository-metrics--completion)
- [⚡ Quickstart & Installation](#-quickstart--installation)
  - [1. Clone & Setup Virtual Environment](#1-clone--setup-virtual-environment)
  - [2. Configure Environment Variables](#2-configure-environment-variables)
  - [3. Ingest Sample Data](#3-ingest-sample-data)
  - [4. Launch FastAPI Server](#4-launch-fastapi-server)
- [🖥️ Usage & Visual Demonstration](#️-usage--visual-demonstration)
- [📡 API & Configuration Reference](#-api--configuration-reference)
  - [Endpoints](#endpoints)
  - [Configuration Variables (`backend/config.py`)](#configuration-variables-backendconfigpy)
- [📂 Project Structure](#-project-structure)
- [🤝 Contributing](#-contributing)
- [📜 License](#-license)

---

## ✨ Project Overview

**SchoolGPT** is a next-generation, privacy-focused institutional AI system built on a **Dual-Engine Retrieval-Augmented Generation (RAG)** architecture. It solves two critical challenges for educational institutions:

1. **Academic Mastery (Textbook RAG)**: Answers curriculum questions directly from standard CBSE / NCERT textbooks with exact chapter, page, and paragraph citations.
2. **Institutional Intelligence (School Ops RAG)**: Ingests structured spreadsheets (Excel, CSV) and internal documents (marks, fee records, attendance, staff logs) to provide instant natural language administrative answers.

All embeddings run **100% locally** using `sentence-transformers/all-MiniLM-L6-v2` with zero cost and high privacy, backed by ultra-fast LPU inference via **Groq**.

---

## 🌟 Key Features

<table>
  <tr>
    <td width="50%">
      <h3>📚 Dual RAG Engines</h3>
      <p>Separate, optimized vector database collections for <b>Academic Textbooks</b> (<code>cbse_textbooks</code>) and <b>Institutional Data</b> (<code>school_intelligence</code>).</p>
    </td>
    <td width="50%">
      <h3>🎯 Smart Auto-Routing</h3>
      <p>Intelligent intent scoring dynamically classifies incoming queries to search the correct knowledge base or greet the user without token overhead.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <h3>⚡ Ultra-Low Latency Inference</h3>
      <p>Powered by <b>Groq LPU Acceleration</b> with fallback-ready high-parameter models (<code>openai/gpt-oss-120b</code>) for sub-second responses.</p>
    </td>
    <td width="50%">
      <h3>🔒 Local Embeddings &amp; Privacy</h3>
      <p>Vector generation executes completely offline on your server via <b>Sentence-Transformers</b>. No student marks or textbook data leaks to third-party embedding APIs.</p>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <h3>📎 Grounded Page Citations</h3>
      <p>Every response returns clickable citation chips containing source document name, chapter, exact page number, and vector cosine relevance scores.</p>
    </td>
    <td width="50%">
      <h3>🎨 Modern Glassmorphism UI</h3>
      <p>Responsive, single-page web app with live ChromaDB chunk counters, drag-and-drop document uploaders, dynamic dark mode, and mobile support.</p>
    </td>
  </tr>
</table>

---

## 🏗️ System Architecture

The following diagram illustrates the lifecycle of queries and ingestion streams in SchoolGPT:

<p align="center">
  <img src="./assets/architecture.svg" alt="SchoolGPT Architecture Flow" width="100%" />
</p>

### Pipeline Breakdown
1. **Ingestion Pipeline**:
   - **PDFs**: Extracted via `pdfplumber`, cleaned, split into 800-character overlapping chunks with page metadata.
   - **Excel / CSV**: Ingested via `pandas` & `openpyxl`, transformed into structured semantic strings retaining tabular relationships.
2. **Vectorization**: Embedded locally into 384-dimensional dense vectors using `all-MiniLM-L6-v2`.
3. **Retrieval**: ChromaDB vector index queries top-$k$ relevant chunks using cosine similarity.
4. **Prompt Engineering & Synthesis**: LangChain / Groq Client synthesizes grounded answers with strict boundary prompts to eliminate hallucinations.

---

## 📊 Repository Metrics & Completion

<p align="center">
  <img src="./assets/progress.svg" alt="Project Completion Metrics" width="100%" />
</p>

---

## ⚡ Quickstart & Installation

### Prerequisites
- **Python 3.10+**
- **Groq API Key** (Free tier available at [console.groq.com](https://console.groq.com))

### 1. Clone & Setup Virtual Environment

```bash
# Clone the repository
git clone https://github.com/yourusername/schoolgpt.git
cd schoolgpt

# Create and activate virtual environment
python -m venv venv

# Windows PowerShell:
.\venv\Scripts\Activate.ps1

# Linux / macOS:
source venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file in the `backend/` directory:

```ini
# backend/.env
GROQ_API_KEY=gsk_your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
```

### 3. Ingest Sample Data

Generate synthetic CBSE textbooks and school intelligence spreadsheets, then index them into ChromaDB:

```bash
cd backend

# Step A: Generate sample textbooks, student marks, and fee tables
python create_sample_data.py

# Step B: Ingest documents into ChromaDB vector database
python ingest.py
```

### 4. Launch FastAPI Server

Start the backend server. It automatically serves the frontend web application at the root URL:

```bash
uvicorn main:app --reload --port 8000
```

Open your browser and navigate to:
👉 **[http://localhost:8000](http://localhost:8000)** (or `http://127.0.0.1:8000`)

---

## 🖥️ Usage & Visual Demonstration

<p align="center">
  <img src="./assets/chat-demo.svg" alt="SchoolGPT Chat Demo" width="100%" />
</p>

### Example Queries to Try:

#### 🧪 Academic Mode (CBSE Science & Math)
- *"What is the balanced equation for photosynthesis and where does it occur?"*
- *"State Ohm's Law and derive the formula for equivalent resistance in parallel."*
- *"Explain the process of double fertilization in angiosperms."*

#### 🏫 School Info Mode (Administrative & Operational)
- *"Which student scored the highest marks in Class 10 Science?"*
- *"List all students who have pending tuition fee balances exceeding ₹5,000."*
- *"Who is the head of the Mathematics department and what are their contact hours?"*

---

## 📡 API & Configuration Reference

### Endpoints

| Method | Endpoint | Description | Request Body |
| :--- | :--- | :--- | :--- |
| `GET` | `/` | Serves the web interface (`frontend/index.html`) | None |
| `GET` | `/docs` | Interactive Swagger API documentation | None |
| `GET` | `/api/stats` | Returns chunk counts in ChromaDB collections | None |
| `POST` | `/api/chat` | Main conversational RAG query endpoint | `{"question": str, "mode": "auto"\|"academic"\|"school"}` |
| `POST` | `/api/upload/pdf` | Uploads & vectorizes a PDF (`academic` or `school`) | `multipart/form-data (file, category)` |
| `POST` | `/api/upload/excel` | Uploads & vectorizes Excel/CSV spreadsheets | `multipart/form-data (file, category)` |

#### Sample `/api/chat` Request & Response:

```bash
curl -X POST "http://localhost:8000/api/chat" \
     -H "Content-Type: application/json" \
     -d '{"question": "What is photosynthesis?", "mode": "auto"}'
```

```json
{
  "answer": "Photosynthesis is the process by which green plants make their own food using sunlight, water, and CO2, releasing oxygen.\n\n*Source: Science_Class10_Sample.pdf (Page 1)*",
  "citations": [
    {
      "book": "Textbook",
      "subject": "Science",
      "chapter": "Life Processes",
      "page": 1,
      "source_file": "Science_Class10_Sample.pdf",
      "relevance_score": 0.683
    }
  ],
  "mode_used": "academic",
  "chunks_found": 4
}
```

---

### Configuration Variables (`backend/config.py`)

| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Local HuggingFace sentence-transformers model (384-dim) |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | Groq LPU LLM model name |
| `CHUNK_SIZE` | `800` | Character count per text chunk |
| `CHUNK_OVERLAP` | `150` | Overlap characters between contiguous chunks |
| `TOP_K_RESULTS` | `4` | Number of vector chunks retrieved per question |
| `ACADEMIC_COLLECTION` | `cbse_textbooks` | ChromaDB collection for academic textbooks |
| `SCHOOL_COLLECTION` | `school_intelligence`| ChromaDB collection for administrative data |

---

## 📂 Project Structure

```
schoolgpt/
│
├── assets/                          # Animated SVGs, diagrams, and README graphics
│   ├── header.svg
│   ├── architecture.svg
│   ├── progress.svg
│   ├── chat-demo.svg
│   └── footer.svg
│
├── backend/                         # FastAPI application & RAG engine
│   ├── api/
│   │   ├── chat.py                  # Routing, memory, & chat endpoint logic
│   │   └── upload.py                # File upload & live vectorization router
│   ├── chroma_db/                   # Persistent ChromaDB vector storage
│   ├── data/
│   │   ├── textbooks/               # CBSE/NCERT textbook PDFs
│   │   └── school_data/             # Excel spreadsheets & school documents
│   ├── ingestion/
│   │   ├── chunker.py               # Text cleaning & character chunker
│   │   ├── embedder.py              # SentenceTransformers & ChromaDB interface
│   │   ├── excel_loader.py          # Tabular spreadsheet parser
│   │   └── pdf_loader.py            # PDF parsing via pdfplumber
│   ├── llm/
│   │   └── groq_client.py           # Groq API client & prompt templates
│   ├── config.py                    # Global configuration & path variables
│   ├── create_sample_data.py        # Synthetic test dataset generator
│   ├── ingest.py                    # Batch vector ingestion CLI
│   ├── main.py                      # FastAPI entry point & static UI mount
│   └── requirements.txt             # Python package dependencies
│
└── frontend/                        # Glassmorphism Single-Page Web App
    ├── app.js                       # Client-side state, API calls, & citations
    ├── index.html                   # HTML5 layout & responsive sidebar
    └── style.css                    # Modern CSS design system & micro-interactions
```

---

## 🤝 Contributing

Contributions make the open-source community an inspiring place to learn, inspire, and create. Any contributions you make are **greatly appreciated**.

1. **Fork the Project**
2. **Create your Feature Branch** (`git checkout -b feature/AmazingFeature`)
3. **Commit your Changes** (`git commit -m 'Add some AmazingFeature'`)
4. **Push to the Branch** (`git push origin feature/AmazingFeature`)
5. **Open a Pull Request**

<p align="center">
  <a href="https://github.com/yourusername/schoolgpt/graphs/contributors">
    <img src="https://contrib.rocks/image?repo=facebook/react" alt="Contributors" />
  </a>
</p>

---

## 📜 License

Distributed under the **MIT License**. See `LICENSE` for more information.

<div align="center">
  <img src="https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge" alt="MIT License" />
</div>

<br/>

<div align="center">
  <img src="./assets/footer.svg" alt="SchoolGPT Footer" width="100%" />
</div>
