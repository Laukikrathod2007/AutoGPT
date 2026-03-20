# 🤖 AutoGPT Dev — Autonomous AI Coding Agent

> An autonomous AI agent that clones any GitHub repository, understands the codebase using AST-level parsing and semantic vector search, and can read, write, and fix code — running tests in a loop until bugs are resolved.

![AutoGPT Dev Screenshot](https://img.shields.io/badge/Status-Active-brightgreen) ![Python](https://img.shields.io/badge/Python-3.11+-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.103+-green) ![LangGraph](https://img.shields.io/badge/LangGraph-0.1+-purple)

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔍 **Semantic Code Search** | AST-chunked FAISS vector search across entire repos |
| 📖 **Read & Write Files** | Agent reads, creates, and modifies code autonomously |
| 🔄 **Autonomous Loop** | Iterates up to 15 times, calling tools, observing results |
| 🧪 **Test-Driven Fixes** | Runs `pytest` after writes and retries on failures |
| 🗺️ **Repo Map** | Generates a structured map of the entire repository |
| 🔐 **Private Repo Support** | Works with private GitHub repos via token |
| 💻 **Local LLM Support** | Use Ollama (Llama3, etc.) instead of OpenAI |
| ⚡ **FastAPI Backend** | Production-ready async REST API |

---

## 🏗️ Architecture

```
┌─────────────┐     ┌──────────────┐     ┌────────────────┐
│  index.html │────▶│  FastAPI API │────▶│  Agent (LangGraph)│
│  (Frontend) │     │  main.py     │     │  reason → act loop│
└─────────────┘     └──────────────┘     └────────────────┘
                           │                      │
                  ┌────────▼────────┐    ┌────────▼────────┐
                  │  RAG Pipeline   │    │     Tools       │
                  │  AST Chunker    │    │  read_file      │
                  │  FAISS Vectors  │    │  write_file     │
                  │  Embedder       │    │  run_tests      │
                  └─────────────────┘    │  search_code    │
                                         │  get_repo_map   │
                                         └─────────────────┘
```

---

## 🚀 Quick Start (Local)

### Prerequisites

- Python 3.11+
- Git
- (Optional) [Ollama](https://ollama.com) for local LLM

### Step 1 — Clone the repo

```bash
git clone https://github.com/Laukikrathod2007/AutoGPT.git
cd AutoGPT
```

### Step 2 — Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3 — Install dependencies

```bash
cd autogpt-dev
pip install -r requirements.txt
```

### Step 4 — Configure environment variables

```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your OpenAI API key
# Get your key from https://platform.openai.com/api-keys
```

Open `.env` in any text editor and set:

```env
OPENAI_API_KEY=sk-your-actual-key-here
```

### Step 5 — Run the backend server

```bash
python main.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8050
```

### Step 6 — Open the frontend

Open `index.html` (in the root `/AutoGPT` folder) in your browser.  
Drag and drop it into Chrome/Firefox, or double-click it.

> 💡 **Tip:** The frontend connects to `http://127.0.0.1:8050` automatically.

---

## 🐳 Quick Start (Docker)

If you prefer Docker — no Python setup needed!

```bash
# 1. Copy and configure your env file
cp autogpt-dev/.env.example autogpt-dev/.env
# Edit .env and add your OPENAI_API_KEY

# 2. Build and run
docker-compose up --build
```

Then open `index.html` in your browser.

---

## 💡 Using the App

1. **Enter a GitHub URL** on the homepage (e.g. `https://github.com/psf/requests`) and click **Clone & Analyze**
2. Browse the file tree, **Explorer**, and **Dependency Map** that appear automatically
3. Switch to the **Agent tab** on the right panel and type a task:
   - `"Tell me what this codebase does"`
   - `"Find any bugs in the authentication code"`
   - `"Add a new endpoint for user logout"`
4. The agent will reason, search code, read files, write fixes, and run tests autonomously

---

## 🔧 Configuration Options

All settings go in `autogpt-dev/.env`:

| Variable | Description | Default |
|---|---|---|
| `OPENAI_API_KEY` | Your OpenAI key (**required** unless using Ollama) | — |
| `GITHUB_TOKEN` | GitHub token for private repos | — |
| `USE_OLLAMA` | Set `true` to use local Ollama instead of OpenAI | `false` |
| `OLLAMA_BASE_URL` | Ollama server URL | `http://localhost:11434` |
| `OLLAMA_MODEL` | Ollama model name | `llama3` |
| `OLLAMA_EMBEDDING_MODEL` | Ollama embedding model | `nomic-embed-text` |
| `LLM_MODEL` | OpenAI model | `gpt-4o` |
| `MAX_ITERATIONS` | Max agent reasoning loops | `15` |

---

## 🦙 Using with Ollama (100% Free, Local)

1. Install Ollama: https://ollama.com
2. Pull models:
   ```bash
   ollama pull llama3
   ollama pull nomic-embed-text
   ```
3. Start Ollama: `ollama serve`
4. In your `.env` set:
   ```env
   USE_OLLAMA=true
   OPENAI_API_KEY=  # Leave empty
   ```

---

## 📁 Project Structure

```
AutoGPT/
├── index.html              # Frontend UI (single HTML file)
├── Dockerfile              # Docker container
├── docker-compose.yml      # Docker Compose
└── autogpt-dev/
    ├── main.py             # FastAPI server & API endpoints
    ├── config.py           # Configuration & environment
    ├── requirements.txt    # Python dependencies
    ├── .env.example        # Environment template
    ├── agent/
    │   ├── agent.py        # LangGraph reasoning loop
    │   └── prompts.py      # System prompts (XML tool format)
    ├── execution/
    │   └── loop.py         # High-level agent orchestration
    ├── ingestion/
    │   ├── clone.py        # GitHub repo cloning
    │   └── parser.py       # File walker & language detection
    ├── rag/
    │   ├── chunker.py      # AST-based code chunking
    │   ├── embedder.py     # OpenAI/Ollama embeddings
    │   └── vector_store.py # FAISS vector database
    └── tools/
        ├── file_ops.py     # read_file / write_file / create_file
        ├── repo_map.py     # Repository structure map
        ├── search.py       # Semantic code search
        └── test_runner.py  # Run pytest in cloned repo
```

---

## 🛠️ Troubleshooting

**"Network Error while cloning"**  
→ Make sure `python main.py` is running in the `autogpt-dev/` folder.  
→ The frontend must be able to reach `http://127.0.0.1:8050`.

**"Failed to ingest ..."** (in server terminal)  
→ These are safe warnings. Binary/lock files are skipped automatically. Ingestion still succeeds.

**Agent says nothing / hangs**  
→ Check your `OPENAI_API_KEY` in `.env` is valid.  
→ If using Ollama, make sure `ollama serve` is running.

**FAISS dimension mismatch error**  
→ Delete `autogpt-dev/vector_store/` folder and re-ingest. This happens when switching between OpenAI and Ollama.

---

## 🤝 Contributing

Pull requests are welcome! Here's how:

```bash
git checkout -b feature/my-feature
git commit -m "feat: add my feature"
git push origin feature/my-feature
# Open a Pull Request on GitHub
```

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

*Built with ❤️ By LAUKIK.... using FastAPI, LangGraph, FAISS, and OpenAI.*
