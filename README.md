# Enterprise Agentic RAG

An agentic retrieval-augmented generation (RAG) application for answering
questions about enterprise documents. The project combines LangGraph,
Qdrant, NeMo Guardrails, local or hosted LLMs, and optional observability.

## Features

- Agent workflow with planning, retrieval, and response-generation nodes
- PDF, HTML, TXT, DOCX, and PPTX document ingestion
- Semantic chunking and vector search with Qdrant
- Gemini embeddings with a local Sentence Transformers fallback
- Local Ollama, Groq, or optional Portkey-backed LLM inference
- NeMo Guardrails for input/output safety
- Conversation memory keyed by a thread ID
- FastAPI backend and Streamlit chat interface
- Optional Logfire tracing

## Architecture

```text
Streamlit UI
    |
    v
FastAPI /query endpoint
    |
    v
LangGraph agent
    |-- Planner
    |-- Qdrant retriever + reranker
    `-- LLM responder
             |
             `-- Ollama / Groq / Portkey

Document ingestion
    |-- Parse and chunk
    |-- Embed
    `-- Index in Qdrant
```

## Prerequisites

- Python 3.12+
- A Qdrant instance (local or cloud)
- One supported LLM backend:
  - Ollama running locally, or
  - A Groq API key
- Optional: a Gemini API key for embeddings and a Logfire token for tracing

## Installation

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

Install the complete application dependencies:

```bash
python -m pip install -r req.txt
```

The project also includes `pyproject.toml` and `uv.lock` for UV-based
dependency management.

## Configuration

Create a `.env` file in the project root:

```dotenv
# Required for Qdrant
QDRANT_CLUSTER_ENDPOINT=http://localhost:6333
QDRANT_API_KEY=

# Embeddings: optional; sentence-transformers is used when unavailable
GEMINI_API_KEY=

# LLM: local Ollama is enabled by default
USE_LOCAL_OLLAMA=true
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL_NAME=mistral:7b

# Or use Groq when local Ollama is disabled
GROQ_API_KEY=
GROQ_FALLBACK_API_KEY=

# Optional local Portkey gateway
USE_PORTKEY_LOCAL=false
PORTKEY_LOCAL_BASE_URL=http://localhost:8787/v1
PORTKEY_CONFIG_ID=

# Optional observability
LOGFIRE_TOKEN=

# Streamlit only
BACKEND_URL=http://localhost:8000
```

`USE_LOCAL_OLLAMA=true` uses Ollama. Set it to `false` and provide
`GROQ_API_KEY` to use Groq directly. The optional Portkey client is enabled
with `USE_PORTKEY_LOCAL=true`.

## Ingest Documents

Place source documents in `DATA/`. The default directory is organized as:

```text
DATA/
├── noisy_data/
└── true_data/
```

Ingest the complete dataset and create the Qdrant collection:

```bash
python -m app.ingestion.processor DATA --wipe
```

Ingest one directory with an explicit source type:

```bash
python -m app.ingestion.processor DATA/true_data true
```

Processed chunks are saved under `processed_data/` and indexed in the
`enterprise_rag_collection` Qdrant collection.

## Run the Application

Start the backend:

```bash
uvicorn app.main:app --reload
```

In a second terminal, start the Streamlit interface:

```bash
streamlit run ui/app.py
```

Open:

- UI: `http://localhost:8501`
- API: `http://localhost:8000`
- API documentation: `http://localhost:8000/docs`

## API

### Health check

```http
GET /
```

### Agent workflow graph

```http
GET /graph
```

Returns a Mermaid-generated PNG of the LangGraph workflow.

### Query

```http
POST /query
Content-Type: application/json

{
  "q": "What does the documentation say about the topic?",
  "thread_id": "user-session-1"
}
```

The response includes the answer, planning steps, status, and retrieved source
chunks. Use the same `thread_id` to retain conversation memory.

## Project Structure

```text
app/
├── agents/           # LangGraph state, workflow, and nodes
├── gateway/          # Ollama, Groq, and Portkey client routing
├── guardrails/       # NeMo Guardrails configuration
├── ingestion/        # Document loaders, chunking, and indexing
├── service/          # Embeddings, Qdrant retrieval, and reranking
├── config.py         # Environment-backed settings
└── main.py           # FastAPI application
ui/
└── app.py            # Streamlit chat interface
DATA/                 # Source documents
processed_data/       # Generated chunk metadata
config.yml            # NeMo model configuration
```

## Development

Run a quick model connectivity check:

```bash
python groq_check.py
```

Generated caches, virtual environments, telemetry files, source datasets, and
processed data are excluded by `.gitignore`.