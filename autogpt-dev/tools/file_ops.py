import os
from config import config

def _resolve_path(filepath: str) -> str:
    """Resolves relative paths to the active repository path."""
    if os.path.isabs(filepath):
        return filepath
    return os.path.join(config.ACTIVE_REPO_PATH, filepath)

def read_file(filepath: str) -> str:
    """Agent tool: Reads the full content of a specified file."""
    print(f"Tool call: read_file(path='{filepath}')")
    full_path = _resolve_path(filepath)
    if not os.path.exists(full_path):
        return f"Error: File {filepath} not found at {full_path}."
        
    try:
        with open(full_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file {filepath}: {e}"

def write_file(filepath: str, content: str) -> str:
    """Agent tool: Overwrites a file with new content. Fails if file doesn't exist."""
    print(f"Tool call: write_file(path='{filepath}')")
    full_path = _resolve_path(filepath)
    if not os.path.exists(full_path):
        return f"Error: File {filepath} does not exist at {full_path}. Use create_file instead."
        
    try:
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Successfully updated {filepath}"
    except Exception as e:
        return f"Error writing file {filepath}: {e}"

def create_file(filepath: str, content: str) -> str:
    """Agent tool: Creates a new file. Fails if it already exists."""
    print(f"Tool call: create_file(path='{filepath}')")
    full_path = _resolve_path(filepath)
    if os.path.exists(full_path):
        return f"Error: File {filepath} already exists at {full_path}. Use write_file to modify."
        
    try:
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, 'x', encoding='utf-8') as f:
            f.write(content)
        return f"Successfully created {filepath}"
    except Exception as e:
         return f"Error creating file {filepath}: {e}"
