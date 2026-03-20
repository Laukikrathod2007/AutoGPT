from rag.vector_store import db

def search_code(query: str, top_k: int = 5) -> list[dict]:
    """
    Agent tool: Semantically search the codebase for specific patterns or logic.
    Returns the top K most relevant code chunks.
    """
    print(f"Tool call: search_code(query='{query}')")
    results = db.search(query, top_k)
    
    formatted_results = []
    for res in results:
        formatted_results.append({
            "file": res.get("filepath", res.get("name")),
            "type": res.get("type"),
            "content": res.get("content")
        })
        
    return formatted_results
