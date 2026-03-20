from config import config
import openai
import urllib.request
import json

def get_embedding(text: str) -> list[float]:
    """Generates an embedding for the given text using OpenAI or Ollama."""
    if config.USE_OLLAMA:
        try:
            req = urllib.request.Request(
                f"{config.OLLAMA_BASE_URL}/api/embeddings",
                data=json.dumps({"model": config.OLLAMA_EMBEDDING_MODEL, "prompt": text}).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=1.0) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data.get("embedding", [0.0] * 768)
        except Exception as e:
            print(f"Ollama Embedding error: {e}")
            return [0.0] * 768
    if not config.OPENAI_API_KEY:
        # Prevent crash in local environments without API key; 1536 is size of text-embedding-3-small
        return [0.0] * 1536
        
    client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
    
    try:
        response = client.embeddings.create(
            input=text,
            model=config.EMBEDDING_MODEL
        )
        return response.data[0].embedding
    except Exception as e:
        print(f"Embedding error: {e}")
        return [0.0] * 1536
