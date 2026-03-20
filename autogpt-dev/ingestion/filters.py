import os

IGNORE_DIRS = {
    ".git", "node_modules", "__pycache__", "dist", "build", 
    ".venv", "venv", ".idea", ".vscode", ".next", "coverage"
}

IGNORE_FILES = {
    ".DS_Store", "package-lock.json", "yarn.lock", "pnpm-lock.yaml", 
    ".gitignore", "Pipfile.lock"
}

IGNORE_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".svg", ".ico", ".gif", ".webp",
    ".min.js", ".map", ".pyc", ".whl", ".tar.gz", ".zip",
    ".mp3", ".mp4", ".wav", ".woff", ".woff2", ".ttf", ".eot"
}

def is_ignored(path: str) -> bool:
    """Returns True if the file or directory should be ignored during ingestion."""
    basename = os.path.basename(path)
    
    if basename in IGNORE_DIRS or basename in IGNORE_FILES:
        return True
    
    _, ext = os.path.splitext(basename)
    if ext.lower() in IGNORE_EXTENSIONS:
        return True
        
    # Exclude dotfiles broadly unless it's like .env (but don't ingest .env anyway)
    if basename.startswith(".") and len(basename) > 1:
        return True
        
    return False
