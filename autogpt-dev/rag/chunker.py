import ast

def chunk_python_file(filepath: str, content: str) -> list[dict]:
    """Uses Python's AST to chunk files intelligently by function and class."""
    chunks = []
    try:
        tree = ast.parse(content)
        
        # File-level summary
        file_summary = {
            "type": "file_summary",
            "name": filepath,
            "content": f"File {filepath} summary. Contains classes and functions.",
            "start_line": 1,
            "end_line": len(content.split('\n'))
        }
        chunks.append(file_summary)
        
        lines = content.split('\n')
        
        for node in ast.iter_child_nodes(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                # Extract source
                start = node.lineno - 1
                end = node.end_lineno
                chunk_src = '\n'.join(lines[start:end])
                
                type_name = "class" if isinstance(node, ast.ClassDef) else "function"
                
                chunks.append({
                    "type": type_name,
                    "name": node.name,
                    "content": chunk_src,
                    "filepath": filepath,
                    "start_line": start + 1,
                    "end_line": end
                })
                
    except SyntaxError:
        # Fallback to naive chunking if syntax error prevents AST parsing
        chunks.append({
            "type": "raw_text",
            "name": filepath,
            "filepath": filepath,
            "content": content[:2000], # Very naive fallback
            "start_line": 1,
            "end_line": len(content.split('\n'))
        })
        
    return chunks

# Note: Tree-sitter would be implemented here for TS/JS/Go/Rust
