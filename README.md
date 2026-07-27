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
```

> `.env` is git-ignored. Never commit real credentials.

## Running

### Start FastAPI backend

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.api:app --host 127.0.0.1 --port 8000
```

Health check: `GET http://127.0.0.1:8000/`

### Start Streamlit frontend

```powershell
.\.venv\Scripts\python.exe -m streamlit run ui/streamlit_app.py
```

## Tests

```powershell
.\.venv\Scripts\python.exe -m pip install pytest httpx
.\.venv\Scripts\python.exe -m pytest
```
