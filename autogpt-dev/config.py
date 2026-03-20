import os
from pydantic import Field
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # App Settings
    DEBUG: bool = True
    MAX_ITERATIONS: int = 15
    
    # Paths
    TEMP_CLONE_PATH: str = "/tmp/autogpt-repos"
    VECTOR_STORE_PATH: str = "./vector_store"
    ACTIVE_REPO_PATH: str = "."
    
    # API Keys
    OPENAI_API_KEY: str = Field(default="")
    GITHUB_TOKEN: str = Field(default="")
    LANGCHAIN_API_KEY: str = Field(default="")
    LANGCHAIN_TRACING_V2: bool = False
    
    # Ollama Local Mode
    USE_OLLAMA: bool = True
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3"
    OLLAMA_EMBEDDING_MODEL: str = "nomic-embed-text"
    
    # Models
    LLM_MODEL: str = "gpt-4o"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    
    class Config:
        env_file = ".env"

config = Settings()

# Ensure critical directories exist
if not os.path.exists(config.TEMP_CLONE_PATH):
    # Failsafe if /tmp doesn't exist on Windows, fallback to standard temp
    if os.name == 'nt':
        config.TEMP_CLONE_PATH = os.path.join(os.environ.get('TEMP', 'C:\\temp'), "autogpt-repos")
    os.makedirs(config.TEMP_CLONE_PATH, exist_ok=True)

os.makedirs(config.VECTOR_STORE_PATH, exist_ok=True)
