# Running the Project on a Windows Laptop

This guide walks through running the Groundwater RAG Chatbot (FastAPI backend + React/Vite frontend) on a Windows machine. Commands are written for **PowerShell**; substitute paths if you use Git Bash or CMD.

---

## 1. Prerequisites

Install the following first. Default installer options are fine unless noted.

| Tool | Version | Where to get it |
|---|---|---|
| Python | 3.11 (3.10–3.12 also work) | https://www.python.org/downloads/windows/ — **tick "Add python.exe to PATH"** |
| Node.js | 18 LTS or newer | https://nodejs.org/en/download (the LTS MSI installer) |
| Git | latest | https://git-scm.com/download/win |
| Visual C++ Build Tools | latest | https://visualstudio.microsoft.com/visual-cpp-build-tools/ — install the *"Desktop development with C++"* workload (some Python wheels need it) |

Open a **new** PowerShell window after installing so the new `PATH` is picked up. Verify:

```powershell
python --version
node --version
npm --version
git --version
```

---

## 2. Get the Code

```powershell
cd $HOME\Documents
git clone https://github.com/Sujalvasale8/llama_duckdb_project.git
cd llama_duckdb_project
```

---

## 3. Configure API Keys

Create a `.env` file at the project root with two keys:

```powershell
@"
GOOGLE_API_KEY=your_google_api_key_here
GROQ_API_KEY=your_groq_api_key_here
"@ | Out-File -Encoding utf8 .env
```

- **Groq key** (required) — sign up at https://console.groq.com and create an API key. The backend uses Groq's `llama-3.3-70b-versatile` model.
- **Google API key** (required for multilingual support) — enable the *Generative Language API* at https://console.cloud.google.com and create an API key.

Replace the placeholder values with your real keys before saving.

---

## 4. Verify the Data Files

The DuckDB tables are built from CSVs that ship with the repo. Confirm they are present:

```powershell
dir Data\ingres
```

You should see at minimum:

```
groundwater_2021.csv
groundwater_2022.csv
groundwater_2023.csv
groundwater_2024.csv
place_mapping.csv
```

If `place_mapping.csv` is missing, generate it once:

```powershell
python generate_place_mapping.py
```

---

## 5. Set Up the Python Backend

### 5.1 Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

> If activation is blocked, run PowerShell **as Administrator** once and execute:
> `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned`
> Close the admin window and reopen a normal PowerShell window before activating again.

You should see `(.venv)` at the start of the prompt.

### 5.2 Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

This pulls in FastAPI, Uvicorn, DuckDB, SQLAlchemy, LlamaIndex, the Groq client, sentence-transformers, and the HuggingFace embedding model wheels. The first install takes a few minutes because of the ML libraries.

### 5.3 Start the backend

```powershell
python server.py
```

The backend listens on **http://localhost:8000**. The first chat request takes ~20–30 seconds while embeddings load and the DuckDB tables are populated; subsequent requests typically respond in 2–3 seconds.

Quick smoke test in a second PowerShell window:

```powershell
curl http://localhost:8000/api/health
```

Expected: `{"status":"ok"}`.

Leave this PowerShell window open — closing it stops the backend.

---

## 6. Set Up the React Frontend

### 6.1 Install dependencies

Open a **new** PowerShell window (so the backend keeps running):

```powershell
cd $HOME\Documents\llama_duckdb_project\chatbot_UI
npm install
```

### 6.2 Start the dev server

```powershell
npm run dev
```

Vite prints the local URL it's serving on, for example:

```
  ➜  Local:   http://localhost:8080/
```

Open that URL in Chrome / Edge / Firefox. The frontend talks to the backend at `http://localhost:8000`, so both PowerShell windows must remain open while you use the chatbot.

---

## 7. Day-to-Day Workflow

Once everything is installed, you only need two PowerShell windows:

**Window 1 — backend**
```powershell
cd $HOME\Documents\llama_duckdb_project
.\.venv\Scripts\Activate.ps1
python server.py
```

**Window 2 — frontend**
```powershell
cd $HOME\Documents\llama_duckdb_project\chatbot_UI
npm run dev
```

Stop either with `Ctrl+C` in its window.

---

## 8. Quick Reference

| Endpoint | Method | Purpose |
|---|---|---|
| `http://localhost:8000/api/health` | GET | Backend liveness check |
| `http://localhost:8000/api/languages` | GET | Supported language codes |
| `http://localhost:8000/api/chat` | POST | Send a chat message |
| `http://localhost:8000/api/history?session_id=…` | GET | Retrieve chat history for a session |
| `http://localhost:8080/` | — | React chatbot UI |

| File | Role |
|---|---|
| `server.py` | FastAPI entry point |
| `rag_pipeline.py` | LlamaIndex router (SQL + vector) |
| `knowledge_base.py` | Glossary / domain documents |
| `trend_analysis.py` | Per-place trend computations |
| `translation_service.py` | Multilingual input/output |
| `ingres.duckdb` | On-disk DuckDB database (auto-created on first run) |
| `Data\ingres\*.csv` | Source CSVs loaded into DuckDB |

---

## 9. Sample Questions to Try

Paste these into the chatbot UI to confirm both routes are working:

- **SQL route** — *"How many places are classified as critical in 2024?"*
- **SQL route** — *"List the top 5 states with the most over_exploited places in 2024."*
- **SQL route** — *"Which 5 places have the largest projected_deficit?"*
- **Knowledge-base route** — *"What does semi-critical mean for groundwater?"*
- **Knowledge-base route** — *"Explain the difference between alluvial and crystalline aquifers."*
