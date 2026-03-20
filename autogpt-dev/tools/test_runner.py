import subprocess
import os
from config import config

def run_tests(path: str = None) -> str:
    """Agent tool: Runs pytest and returns the standard output."""
    print(f"Tool call: run_tests(path='{path}')")
    
    cmd = ["pytest"]
    if path:
        cmd.append(path)
        
    try:
        result = subprocess.run(
            cmd,
            cwd=config.ACTIVE_REPO_PATH,
            capture_output=True,
            text=True,
            timeout=30  # Prevent hanging tests
        )
        
        output = result.stdout
        if result.stderr:
            output += f"\nERRORS:\n{result.stderr}"
            
        if result.returncode == 0:
            return f"SUCCESS:\n{output}"
        else:
            return f"FAILED:\n{output}"
            
    except subprocess.TimeoutExpired:
        return "FAILED: Tests timed out after 30 seconds."
    except Exception as e:
        return f"FAILED: Error running tests: {e}"
