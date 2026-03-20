import os
from ingestion.filters import is_ignored
from config import config

def get_repo_map(root_dir: str = None) -> str:
    """Agent tool: Returns a hierarchical map of the repository structure."""
    if root_dir is None:
        root_dir = config.ACTIVE_REPO_PATH
    print(f"Tool call: get_repo_map(root='{root_dir}')")
    repo_map = []
    
    for root, dirs, files in os.walk(root_dir):
        # Filter directories in-place
        dirs[:] = [d for d in dirs if not is_ignored(d)]
        
        level = root.replace(root_dir, '').count(os.sep)
        indent = ' ' * 4 * level
        repo_map.append(f"{indent}{os.path.basename(root)}/")
        
        subindent = ' ' * 4 * (level + 1)
        for f in files:
            if not is_ignored(f):
                repo_map.append(f"{subindent}{f}")
                
    return '\n'.join(repo_map)
