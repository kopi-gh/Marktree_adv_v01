# SPEC000 — Security Cleanup and Development Environment Verification

## 1. Purpose

This task is a small validation task for the current project.

The main goals are:

1. Verify that Qoder can correctly read and modify the repository.
2. Verify that Git branch, commit, and diff workflows work correctly.
3. Verify that the Python environment and project dependencies can be installed.
4. Verify that the FastAPI backend and Streamlit frontend can start successfully.
5. Remove the exposed OpenAI API key from the current project files.
6. Add a minimal automated test to confirm that the basic project environment works.

This task must remain small. Do not add RAG, Agent, Skill, Vector DB, MCP, Docker, AWS, database, authentication, or new business features in SPEC000.

---

## 2. Working Branch

All changes must be made on the following branch:

```text
spec000
```

Before modifying files, confirm that the current Git branch is `spec000`.

Do not modify or commit directly to `main`.

---

## 3. Existing Project

The current project contains:

```text
app/
  analyzer.py
  api.py
  llm_client.py

ui/
  streamlit_app.py

data/
  sample_report.csv

requirements.txt
.env.example
.gitignore
```

The current application uses:

* Python
* pandas
* FastAPI
* Streamlit
* OpenAI API

Do not redesign the current architecture in this task.

---

## 4. Security Cleanup

### 4.1 Remove the exposed API key

The current `.env.example` contains a real OpenAI API key.

Replace its contents with safe placeholder values:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4.1-mini
```

No real API key, password, token, credential, or secret may exist in any tracked project file after this task.

### 4.2 Local environment file

The real API key must only be stored locally in:

```text
.env
```

Confirm that `.env` remains included in `.gitignore`.

Do not commit `.env`.

### 4.3 Important limitation

The old OpenAI API key must be revoked manually by the repository owner through the OpenAI account dashboard.

Qoder must not attempt to access the OpenAI account or generate a new API key.

For SPEC000, do not rewrite the entire Git history unless explicitly instructed later. Only remove the exposed key from the current branch files and clearly report that the old key may still exist in previous Git commits.

---

## 5. Environment Verification

Use the existing project structure and dependencies.

### 5.1 Python version

Confirm the Python version used for the project.

Preferred version:

```text
Python 3.11
```

Python 3.12 is acceptable if all current dependencies work correctly.

Document the actual tested version in the final implementation report.

### 5.2 Virtual environment

Verify that a Python virtual environment can be created and activated.

Recommended folder:

```text
.venv
```

On Windows PowerShell, activation may be blocked by the PowerShell execution policy. If that happens, do not make unsafe permanent system-wide changes.

The project may be run without activating the environment by calling its Python executable directly, for example:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 5.3 Install dependencies

Install all dependencies from:

```text
requirements.txt
```

The installation must complete without unresolved dependency errors.

Do not add large frameworks or unrelated libraries.

---

## 6. Minimal Code Verification

### 6.1 Python syntax check

Verify that the Python files compile successfully.

Suggested command:

```powershell
.\.venv\Scripts\python.exe -m compileall app ui
```

The command must complete without syntax errors.

### 6.2 FastAPI startup

Start the FastAPI backend using the existing application.

Suggested command:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.api:app --host 127.0.0.1 --port 8000
```

Verify that:

```text
GET http://127.0.0.1:8000/
```

returns a successful response containing:

```json
{
  "status": "ok",
  "service": "amazon-ads-analyzer"
}
```

### 6.3 Streamlit startup

Start the Streamlit frontend.

Suggested command:

```powershell
.\.venv\Scripts\python.exe -m streamlit run ui/streamlit_app.py
```

Verify that the Streamlit page opens without an immediate Python exception.

For SPEC000, it is not necessary to redesign the UI.

### 6.4 OpenAI API behavior

The application must not require a real OpenAI API call for the basic health check or startup verification.

When `OPENAI_API_KEY` is missing, the application may show a clear error only when the user explicitly requests AI report generation.

Do not place a test API key inside the source code.

---

## 7. Minimal Automated Test

Add a small `tests` directory if it does not exist.

Create at least one automated test for the FastAPI health endpoint.

Suggested file:

```text
tests/test_health.py
```

The test should verify:

1. The endpoint returns HTTP 200.
2. The JSON response contains `status = "ok"`.
3. The JSON response contains the expected service name.

Add only the dependencies required to run the test.

Use `pytest`.

Suggested test command:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

All tests must pass.

---

## 8. Documentation

Add a short section to `README.md`, or create `README.md` if it does not exist.

Include only the following basic information:

1. Project purpose.
2. Python version used.
3. How to create the virtual environment.
4. How to install dependencies.
5. How to create a local `.env`.
6. How to start FastAPI.
7. How to start Streamlit.
8. How to run tests.

Do not write extensive architecture documentation in SPEC000.

---

## 9. Git Requirements

Before completing the task:

1. Confirm the active branch is `spec000`.
2. Review `git status`.
3. Ensure `.env` is not tracked.
4. Ensure no real API key appears in the changed files.
5. Review the final Git diff.
6. Commit the completed changes to the `spec000` branch.

Recommended commit message:

```text
Complete SPEC000 security cleanup and environment verification
```

Do not merge the branch into `main`.

Do not force-push or rewrite repository history in this task.

---

## 10. Out of Scope

The following items must not be implemented in SPEC000:

* RAG
* Vector database
* Agent framework
* AI Skills
* MCP server
* AWS deployment
* Docker
* Database
* Authentication
* User accounts
* New Amazon advertising analysis rules
* Major refactoring
* UI redesign
* Multi-agent workflow
* Git history rewriting

---

## 11. Acceptance Criteria

SPEC000 is complete only when all conditions below are satisfied:

* [ ] Work was performed on the `spec000` branch.
* [ ] The real OpenAI API key was removed from `.env.example`.
* [ ] `.env.example` contains only placeholder values.
* [ ] `.env` remains ignored by Git.
* [ ] No new secret was committed.
* [ ] The Python virtual environment can be created.
* [ ] Dependencies can be installed from `requirements.txt`.
* [ ] `python -m compileall app ui` succeeds.
* [ ] FastAPI starts successfully.
* [ ] The FastAPI health endpoint returns HTTP 200.
* [ ] Streamlit starts without an immediate Python exception.
* [ ] At least one health endpoint test was added.
* [ ] All pytest tests pass.
* [ ] Basic local setup instructions are documented.
* [ ] Changes were committed to the `spec000` branch.
* [ ] No out-of-scope feature was added.

---

## 12. Final Report Required from Qoder

After implementation, provide a concise report containing:

1. Files created.
2. Files modified.
3. Python version used.
4. Commands executed.
5. Test results.
6. FastAPI startup result.
7. Streamlit startup result.
8. Git branch and commit hash.
9. Any unresolved issue.
10. Confirmation that the exposed key was removed from current tracked files.
11. Warning that the repository owner must manually revoke the old key and that it may remain in previous Git history.
