# Amazon Ads Search Term Analyzer

Analyze Amazon Advertising search term reports and generate AI-powered insights.

## Python Version

Tested with Python 3.10.11 (Python 3.11+ recommended).

## Setup

### 1. Create virtual environment

```powershell
python -m venv .venv
```

### 2. Install dependencies

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Create local `.env`

Copy `.env.example` to `.env` and fill in your real API key:

```powershell
copy .env.example .env
```

Edit `.env`:

```env
OPENAI_API_KEY=your_real_key_here
OPENAI_MODEL=gpt-4.1-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
MCP_SERVER_URL=http://127.0.0.1:8001/mcp
```

> `.env` is git-ignored. Never commit real credentials.

## Running

The application requires three processes:

### 1. Start MCP Server (knowledge search)

```powershell
.\.venv\Scripts\python.exe -m app.mcp_server
```

MCP endpoint: `http://127.0.0.1:8001/mcp`

### 2. Start FastAPI backend

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.api:app --host 127.0.0.1 --port 8000
```

Health check: `GET http://127.0.0.1:8000/`

### 3. Start Streamlit frontend

```powershell
.\.venv\Scripts\python.exe -m streamlit run ui/streamlit_app.py
```

## Tests

```powershell
.\.venv\Scripts\python.exe -m pip install pytest httpx
.\.venv\Scripts\python.exe -m pytest
```
