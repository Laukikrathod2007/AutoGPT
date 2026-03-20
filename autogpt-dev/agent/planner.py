from config import config
import openai
import json

def decompose_task(task: str) -> list[str]:
    """Breaks down a complex user goal into discrete sub-tasks."""
    prompt = f"""
    You are a senior software architect. Decompose this goal into 3-5 concrete steps:
    Goal: {task}
    
    Output ONLY a JSON array of strings representing the steps.
    """
    
    if config.USE_OLLAMA:
        try:
            import urllib.request
            req = urllib.request.Request(
                f"{config.OLLAMA_BASE_URL}/api/chat",
                data=json.dumps({
                    "model": config.OLLAMA_MODEL,
                    "messages": [{"role": "user", "content": prompt}],
                    "stream": False
                }).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                content = data.get("message", {}).get("content", "[]")
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                result = json.loads(content)
                return result if isinstance(result, list) else result.get("steps", [task])
        except Exception as e:
            print(f"Ollama Planning error: {e}")
            return [task]

    if not config.OPENAI_API_KEY:
        return [task]
        
    client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
    
    try:
        response = client.chat.completions.create(
            model=config.LLM_MODEL,
            messages=[{"role": "user", "content": prompt}]
        )
        content = response.choices[0].message.content
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
            
        result = json.loads(content)
        if isinstance(result, list):
            return result
        return result.get("steps", [task])
            
    except Exception as e:
        print(f"Planning error: {e}")
        return [task]
