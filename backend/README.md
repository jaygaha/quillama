# Backend

FastAPI backend for Quillama. It proxies requests to Ollama, manages chat sessions in a local SQLite database, and handles JWT-based auth.

## Stack

- FastAPI + Uvicorn
- SQLModel / SQLAlchemy with SQLite
- httpx for Ollama API calls
- pdfplumber for document context extraction

## Setup

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running

```bash
uvicorn src.main:app --reload --port 5051
```

The API will be available at http://localhost:5051. Interactive docs are at http://localhost:5051/docs.

## Database

SQLite is used by default. The database file (`quillama.db`) is created automatically on first run. It is not committed to version control.
