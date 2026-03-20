import os
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from config import config
from ingestion.clone import clone_repository
from execution.loop import run_execution_loop

app = FastAPI(
    title="AutoGPT Dev API",
    description="Autonomous Agent Backend",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class RepoRequest(BaseModel):
    repo_url: str
    branch: str = "main"

class TaskRequest(BaseModel):
    query: str

class FileRequest(BaseModel):
    filepath: str

@app.get("/", response_class=HTMLResponse)
def read_root():
    html_path = os.path.join(os.path.dirname(__file__), "..", "index.html")
    with open(html_path, "r", encoding="utf-8") as f:
        return f.read()

@app.post("/api/ingest")
def ingest_repo(req: RepoRequest):
    try:
        repo_path = clone_repository(req.repo_url, req.branch)
        config.ACTIVE_REPO_PATH = repo_path
        from ingestion.parser import walk_repository
        from rag.chunker import chunk_python_file
        from rag.vector_store import db
        import os
        
        files = walk_repository(repo_path)
        db.clear() # Clear existing vectors to prevent cross-repo pollution
        
        for file_info in files:
            path = file_info["absolute_path"]
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                if file_info["language"] == "python":
                    chunks = chunk_python_file(path, content)
                else:
                    chunks = [{
                        "type": "raw_text",
                        "name": os.path.basename(path),
                        "filepath": path,
                        "content": content[:2000],
                        "start_line": 1,
                        "end_line": len(content.split('\n'))
                    }]
                db.add_chunks(chunks)
            except Exception as read_err:
                print(f"Failed to ingest {path}: {read_err}")
                
        return {
            "status": "success", 
            "message": f"Repo {req.repo_url} correctly cloned and ingested.",
            "repo_name": os.path.basename(repo_path),
            "files": files,
            "file_count": len(files)
        }
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/api/file")
def read_repo_file(req: FileRequest):
    try:
        from tools.file_ops import read_file
        content = read_file(req.filepath)
        return {"status": "success", "content": content}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/api/settings")
def get_settings():
    return {
        "openai_api_key": config.OPENAI_API_KEY,
        "llm_model": "local" if config.USE_OLLAMA else config.LLM_MODEL
    }

@app.post("/api/settings")
def update_settings(req: dict):
    if "openai_api_key" in req:
        config.OPENAI_API_KEY = req["openai_api_key"]
    if "llm_model" in req:
        model = req["llm_model"]
        if model.lower() == "local":
            config.USE_OLLAMA = True
        else:
            config.USE_OLLAMA = False
            config.LLM_MODEL = model
    return {"status": "success"}

@app.post("/api/agent")
def run_agent(req: TaskRequest):
    try:
        result = run_execution_loop(req.query)
        # result now has messages, status, iterations directly
        msgs = result.get("messages", [])
        # Get the last assistant message (skip system/tool/user)
        final_content = ""
        for msg in reversed(msgs):
            c = msg.get("content", "") if isinstance(msg, dict) else getattr(msg, "content", "")
            role = msg.get("role", "") if isinstance(msg, dict) else getattr(msg, "role", "")
            if role == "assistant" and c and "DONE" not in c:
                final_content = c
                break
        if not final_content and msgs:
            last = msgs[-1]
            final_content = last.get("content", "") if isinstance(last, dict) else getattr(last, "content", "")
        
        res_text = f"{final_content}\n\n---\n*({result['status']} after {result['iterations']} iterations)*"
        return {"status": "success", "response": res_text}
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"status": "error", "response": str(e)}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8050, reload=config.DEBUG)
