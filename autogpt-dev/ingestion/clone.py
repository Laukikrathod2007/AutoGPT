import os
import shutil
import git
from config import config

def clone_repository(repo_url: str, branch: str = "main") -> str:
    """Clones a GitHub repository to the temporary directory securely."""
    # Extract repo name from URL safely
    repo_name = repo_url.rstrip("/").split("/")[-1]
    if repo_name.endswith(".git"):
        repo_name = repo_name[:-4]
        
    target_dir = os.path.join(config.TEMP_CLONE_PATH, repo_name)
    
    # Clear if already exists (avoids stale state)
    if os.path.exists(target_dir):
        import stat
        def remove_readonly(func, path, _):
            os.chmod(path, stat.S_IWRITE)
            func(path)
        shutil.rmtree(target_dir, onerror=remove_readonly)
        
    # Inject token if private
    clone_url = repo_url
    if config.GITHUB_TOKEN and "github.com" in repo_url and "@" not in repo_url:
        protocol = "https://"
        if repo_url.startswith(protocol):
            clone_url = repo_url.replace(protocol, f"{protocol}{config.GITHUB_TOKEN}@")
            
    print(f"Cloning {repo_url} branch {branch} into {target_dir}...")
    git.Repo.clone_from(clone_url, target_dir, branch=branch, depth=1, env={"GIT_TERMINAL_PROMPT": "0"})
    
    return target_dir

def cleanup_repository(target_dir: str):
    """Deletes the cloned repository after session ends to maintain security."""
    if os.path.exists(target_dir) and target_dir.startswith(config.TEMP_CLONE_PATH):
        try:
            # handle read-only files on windows during tree deletion
            import stat
            def remove_readonly(func, path, _):
                os.chmod(path, stat.S_IWRITE)
                func(path)
            shutil.rmtree(target_dir, onerror=remove_readonly)
        except Exception as e:
            print(f"Warning: Failed to cleanup {target_dir}: {e}")
