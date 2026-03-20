import os
from .filters import is_ignored

# Mapping extensions to language identifiers for tree-sitter or AST parsers
LANGUAGE_MAP = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".jsx": "javascript",
    ".tsx": "typescript",
    ".go": "go",
    ".java": "java",
    ".rb": "ruby",
    ".rs": "rust"
}

def detect_language(filepath: str) -> str:
    """Returns the primary language of the file based on extension."""
    _, ext = os.path.splitext(filepath)
    return LANGUAGE_MAP.get(ext.lower(), "text")

def walk_repository(repo_path: str):
    """
    Recursively walks the repository, filtering out noise.
    Returns a list of dicts with file metadata.
    """
    valid_files = []
    
    for root, dirs, files in os.walk(repo_path):
        # Modify dirs in-place to skip ignored directories
        dirs[:] = [d for d in dirs if not is_ignored(d)]
        
        for file in files:
            if is_ignored(file):
                continue
                
            full_path = os.path.join(root, file)
            rel_path = os.path.relpath(full_path, repo_path)
            lang = detect_language(full_path)
            
            # Simple text approximation (skip large binaries)
            if os.path.getsize(full_path) > 1024 * 1024:  # > 1MB
                continue
                
            valid_files.append({
                "absolute_path": full_path,
                "relative_path": rel_path,
                "language": lang,
            })
            
    return valid_files
