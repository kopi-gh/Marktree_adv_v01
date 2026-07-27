# SPEC001 — Minimal Skill, Agent, RAG, Vector DB and MCP Integration

## 1. Purpose

Implement the smallest working integration of:

* Skill
* Single AI Agent
* RAG
* Chroma Vector Database
* MCP Server

The current pandas analysis, FastAPI backend and Streamlit frontend must continue working.

The goal is to demonstrate a complete technical flow, not to build a production-ready architecture.

AWS deployment, Docker and automatic Amazon Ads modification are not included in SPEC001.

---

## 2. Working Branch

All changes must be made on:

```text
spec001
```

Do not modify or commit directly to `main`.

---

## 3. Required Demo Flow

The completed application must support this flow:

```text
User uploads Amazon Ads report
        ↓
Existing pandas analysis runs
        ↓
User clicks "Run PPC Advisor Agent"
        ↓
Agent loads the Amazon PPC Skill
        ↓
Agent connects to MCP Server
        ↓
Agent calls the MCP knowledge search tool
        ↓
MCP Server searches Chroma Vector DB
        ↓
Relevant Markdown knowledge is returned
        ↓
Agent generates structured PPC recommendations
        ↓
Streamlit displays recommendations and sources
```

The Agent must make at least one real MCP tool call during the demo.

---

## 4. Dependencies

Add only the dependencies required for this implementation.

Expected new dependencies:

```text
openai-agents
chromadb
mcp
```

Use the existing OpenAI API key from the local `.env`.

Add the embedding model setting to `.env.example`:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4.1-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
MCP_SERVER_URL=http://127.0.0.1:8001/mcp
```

No real credential may be committed.

Do not add LangChain or LlamaIndex.

---

## 5. Skill

Create:

```text
skills/amazon_ppc_analysis/SKILL.md
```

The file must contain a small reusable instruction set for the Agent.

Suggested metadata:

```yaml
---
name: amazon-ppc-analysis
description: Analyze Amazon Ads report results and generate evidence-based PPC recommendations.
---
```

The Skill instructions must require the Agent to:

1. Use the existing pandas analysis as the source of numeric facts.
2. Not recalculate metrics unless required.
3. Search the RAG knowledge base before producing recommendations.
4. Distinguish official principles from internal project rules.
5. Include evidence, confidence, limitations and risks.
6. Operate in recommendation-only mode.
7. Never claim that it modified an Amazon Ads account.

Create a simple Python loader:

```text
app/skill_loader.py
```

It only needs to read `SKILL.md` and return its text.

Dynamic Skill discovery and multiple Skills are not required.

---

## 6. RAG and Chroma

The project already contains Markdown files in:

```text
knowledge/
```

Create:

```text
app/rag_service.py
```

It must provide two basic functions:

```python
build_or_load_index()
search_knowledge(query: str, top_k: int = 3)
```

### Indexing requirements

1. Read all `.md` files inside `knowledge/`.
2. Split each document into small text chunks.
3. Generate embeddings using:

```text
text-embedding-3-small
```

4. Save the chunks and embeddings in Chroma.
5. Store the following metadata for each chunk:

```text
source_file
title
chunk_id
```

Use a persistent local Chroma directory:

```text
data/chroma/
```

Add this directory to `.gitignore`.

### Startup behavior

When the MCP Server starts:

* If the Chroma collection already contains data, reuse it.
* If it is empty, build the index automatically.
* Do not rebuild the index on every query.

### Retrieval result

`search_knowledge()` must return a simple structure:

```json
[
  {
    "content": "Retrieved knowledge text",
    "source_file": "04_high_acos_actions.md",
    "chunk_id": "04_high_acos_actions_3",
    "distance": 0.123
  }
]
```

Complex reranking, hybrid search and metadata filtering are not required.

---

## 7. MCP Server

Create:

```text
app/mcp_server.py
```

Use the Python MCP SDK and FastMCP.

Run the MCP Server using Streamable HTTP on:

```text
http://127.0.0.1:8001/mcp
```

Expose only one MCP tool:

```text
search_ads_knowledge
```

Suggested interface:

```python
search_ads_knowledge(query: str, top_k: int = 3)
```

The tool must:

1. Validate the query.
2. Call `search_knowledge()`.
3. Return the retrieved text and source metadata.
4. Return a clear error if the knowledge base is unavailable.

Do not expose write operations.

Do not add authentication in SPEC001.

---

## 8. Single Agent

Create:

```text
app/agent_service.py
```

Use the OpenAI Agents SDK.

Create only one Agent:

```text
Amazon PPC Advisor Agent
```

The Agent must:

1. Load instructions from `SKILL.md`.
2. Receive a reduced version of the existing pandas analysis.
3. Connect to the MCP Server through Streamable HTTP.
4. Call `search_ads_knowledge` at least once.
5. Generate a structured recommendation report.

Reuse the current logic that limits the amount of report data sent to the model.

Do not send the complete uploaded CSV to the Agent.

### Agent input

The Agent input should include:

* Summary metrics
* Category counts
* Top winners
* Waste terms
* High ACoS terms
* Low-conversion terms
* Scaling opportunities

Limit each list to a reasonable number of rows, such as 5 or 10.

### Agent output

Use a Pydantic model or structured JSON output.

Minimum output:

```json
{
  "executive_summary": "Overall PPC diagnosis",
  "recommendations": [
    {
      "target": "search term or keyword",
      "action": "negative_candidate",
      "reason": "Reason for the recommendation",
      "confidence": "medium",
      "evidence": "Relevant report evidence",
      "knowledge_sources": [
        "02_negative_search_term_rules.md"
      ]
    }
  ],
  "limitations": [
    "Product margin was not provided."
  ],
  "risks": [
    "The attribution window may not be complete."
  ],
  "tools_used": [
    "search_ads_knowledge"
  ]
}
```

Allowed confidence values:

```text
low
medium
high
```

The final output must include at least one knowledge source when retrieval succeeds.

---

## 9. FastAPI Integration

Add a new endpoint:

```text
POST /generate-agent-report
```

Input:

```text
Existing analysis JSON
```

Output:

```text
Structured Agent report
```

The endpoint must:

1. Validate that analysis data exists.
2. Call the Agent service.
3. Return a clear error if the MCP Server is unavailable.
4. Return a clear error if the OpenAI API key is missing.
5. Not affect the existing `/analyze` endpoint.

The existing non-Agent report endpoint may remain unchanged.

---

## 10. Streamlit Integration

Add a new button:

```text
Run PPC Advisor Agent
```

The button must be available after the normal pandas analysis is complete.

Display:

### Agent Summary

Show the executive summary.

### Recommendations

Show the structured recommendations in a table or readable list.

### Knowledge Sources

Show the Markdown filenames retrieved through RAG.

### Limitations and Risks

Show the Agent’s limitations and risks.

### Technical Status

Display a small technical status section:

```text
Skill: amazon-ppc-analysis
Agent: Amazon PPC Advisor Agent
RAG: Enabled
Vector DB: Chroma
MCP Tool: search_ads_knowledge
Execution Mode: Recommendation Only
```

Do not redesign the complete Streamlit interface.

---

## 11. Running the Application

The local application requires three processes.

### MCP Server

```powershell
.\.venv\Scripts\python.exe -m app.mcp_server
```

### FastAPI

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.api:app --host 127.0.0.1 --port 8000
```

### Streamlit

```powershell
.\.venv\Scripts\python.exe -m streamlit run ui/streamlit_app.py
```

Update `README.md` with these commands.

---

## 12. Minimal Tests

Keep tests simple.

Add tests for:

1. `SKILL.md` can be loaded.
2. Markdown files are found in `knowledge/`.
3. Document chunking returns at least one chunk.
4. The existing FastAPI health test still passes.
5. The new Agent endpoint returns a clear validation error for invalid input.

Tests must not make real OpenAI API calls by default.

Real Agent, embedding and MCP tests may be performed manually.

---

## 13. Manual Acceptance Test

Use this test flow:

1. Start the MCP Server.
2. Confirm the MCP Server starts without an exception.
3. Start FastAPI.
4. Start Streamlit.
5. Upload the sample Amazon Ads report.
6. Run the existing pandas analysis.
7. Click `Run PPC Advisor Agent`.
8. Confirm the Agent calls `search_ads_knowledge`.
9. Confirm Chroma returns knowledge chunks.
10. Confirm the final report contains:

* Recommendations
* Evidence
* Confidence
* Knowledge sources
* Limitations
* Risks

11. Confirm the current CSV export still works.

---

## 14. Out of Scope

Do not implement:

* Multiple Agents
* Multiple Skills
* Dynamic Skill selection
* LangChain
* LlamaIndex
* Pinecone
* PostgreSQL
* User authentication
* Amazon Ads API
* Automatic advertising changes
* Human approval workflow
* Docker
* AWS deployment
* CI/CD
* Streaming Agent output
* Conversation memory
* Complex UI redesign
* Production MCP security

---

## 15. Acceptance Criteria

SPEC001 is complete when:

* [ ] Work is performed on the `spec001` branch.
* [ ] Existing pandas analysis still works.
* [ ] `SKILL.md` exists and is loaded by the Agent.
* [ ] All Markdown files under `knowledge/` are indexed.
* [ ] Chroma persists the vector index locally.
* [ ] MCP Server exposes `search_ads_knowledge`.
* [ ] The Agent connects to the MCP Server.
* [ ] The Agent makes at least one MCP tool call.
* [ ] RAG results contain source filenames.
* [ ] The Agent produces structured recommendations.
* [ ] Streamlit displays recommendations and sources.
* [ ] Existing tests continue to pass.
* [ ] New minimal tests pass.
* [ ] No real API key is committed.
* [ ] README contains the updated run instructions.
* [ ] No out-of-scope feature is added.

---

## 16. Final Report Required from Qoder

After implementation, provide:

1. Files created.
2. Files modified.
3. Dependencies added.
4. Commands executed.
5. Automated test results.
6. Manual test results.
7. MCP Server URL.
8. Number of knowledge files indexed.
9. Number of Chroma chunks created.
10. Confirmation that the Agent called the MCP tool.
11. Example knowledge sources returned.
12. Git branch and commit hash.
13. Any unresolved issue.

Recommended commit message:

```text
Complete SPEC001 minimal Agent RAG Chroma MCP integration
```

Do not commit `spec001`
Do not merge `spec001` into `main`.
