from langgraph.graph import StateGraph, END
from typing import TypedDict, Annotated, Sequence
import operator
from config import config
import openai
import json
import urllib.request
import re
from tools.search import search_code
from tools.file_ops import read_file, write_file, create_file
from tools.test_runner import run_tests
from tools.repo_map import get_repo_map
from .prompts import SYSTEM_PROMPT

class AgentState(TypedDict):
    messages: Annotated[Sequence[dict], operator.add]
    task: str
    iterations: int
    status: str
    
class Agent:
    def __init__(self):
        self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
        self.max_iterations = config.MAX_ITERATIONS
        self.workflow = self._build_graph()
        
    def _build_graph(self):
        workflow = StateGraph(AgentState)
        
        # simplified mock structure for LangGraph loop
        workflow.add_node("reason", self.reason)
        workflow.add_node("act", self.act)
        
        workflow.add_edge("reason", "act")
        workflow.add_conditional_edges(
            "act",
            self.should_continue,
            {
                "continue": "reason",
                "end": END
            }
        )
        
        workflow.set_entry_point("reason")
        return workflow.compile()
        
    def reason(self, state: AgentState):
        if not state.get("messages"):
            state["messages"] = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": state["task"]}
            ]
            
        print(f"Iteration {state['iterations']}/{self.max_iterations}: Reasoning...")
        
        if config.USE_OLLAMA:
            try:
                req = urllib.request.Request(
                    f"{config.OLLAMA_BASE_URL}/api/chat",
                    data=json.dumps({
                        "model": config.OLLAMA_MODEL,
                        "messages": state["messages"],
                        "stream": False
                    }).encode("utf-8"),
                    headers={"Content-Type": "application/json"}
                )
                with urllib.request.urlopen(req, timeout=120.0) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    msg_content = data.get("message", {}).get("content", "DONE. (Ollama Fallback)")
                    return {"messages": [{"role": "assistant", "content": msg_content}], "iterations": state["iterations"] + 1}
            except Exception as e:
                print(f"Ollama Error: {e}")
                return {"messages": [{"role": "assistant", "content": f"DONE. (Local Error: {str(e)})"}], "iterations": state["iterations"] + 1}

        # Guard clause for empty API key in OpenAI simulation mode
        if not config.OPENAI_API_KEY:
            return {"messages": [{"role": "assistant", "content": "DONE. (Simulated)"}], "iterations": state["iterations"] + 1}
            
        try:
            response = self.client.chat.completions.create(
                model=config.LLM_MODEL,
                messages=state["messages"]
            )
            msg = response.choices[0].message
            return {"messages": [{"role": "assistant", "content": msg.content}], "iterations": state["iterations"] + 1}
        except Exception as e:
            print(f"LLM Error: {e}")
            return {"messages": [{"role": "assistant", "content": "DONE. (Error fallback)"}], "iterations": state["iterations"] + 1}
        
    def act(self, state: AgentState):
        """Executes tool calls specified by the reasoning step."""
        last_msg = state["messages"][-1].get("content", "")
        results = []
        
        # Parse XML-like tool blocks
        tool_blocks = re.findall(r'<tool>(.*?)</tool>', last_msg, re.DOTALL)
        
        for block in tool_blocks:
            name_match = re.search(r'<name>(.*?)</name>', block, re.DOTALL)
            if not name_match:
                continue
            name = name_match.group(1).strip()
            
            if name == "read_file":
                path_match = re.search(r'<path>(.*?)</path>', block, re.DOTALL)
                if path_match:
                    path = path_match.group(1).strip()
                    results.append(f"read_file({path}) result:\n{read_file(path)}")
                    
            elif name == "write_file":
                path_match = re.search(r'<path>(.*?)</path>', block, re.DOTALL)
                content_match = re.search(r'<content>(.*?)</content>', block, re.DOTALL)
                if path_match and content_match:
                    path = path_match.group(1).strip()
                    content = content_match.group(1).strip()
                    # Strip hallucinated markdown ticks
                    if content.startswith("```"):
                        content = re.sub(r'^```[\w]*\n?', '', content)
                        content = re.sub(r'\n?```$', '', content)
                    results.append(f"write_file({path}) result:\n{write_file(path, content)}")
                    
            elif name == "create_file":
                path_match = re.search(r'<path>(.*?)</path>', block, re.DOTALL)
                content_match = re.search(r'<content>(.*?)</content>', block, re.DOTALL)
                if path_match and content_match:
                    path = path_match.group(1).strip()
                    content = content_match.group(1).strip()
                    if content.startswith("```"):
                        content = re.sub(r'^```[\w]*\n?', '', content)
                        content = re.sub(r'\n?```$', '', content)
                    results.append(f"create_file({path}) result:\n{create_file(path, content)}")
                    
            elif name == "search_code":
                query_match = re.search(r'<query>(.*?)</query>', block, re.DOTALL)
                if query_match:
                    query = query_match.group(1).strip()
                    results.append(f"search_code({query}) result:\n{search_code(query)}")
                    
            elif name == "run_tests":
                path_match = re.search(r'<path>(.*?)</path>', block, re.DOTALL)
                path = path_match.group(1).strip() if path_match else None
                if path and "leave empty to run all" in path.lower():
                    path = None
                results.append(f"run_tests({path}) result:\n{run_tests(path)}")
                
            elif name == "get_repo_map":
                results.append(f"get_repo_map() result:\n{get_repo_map()}")

        if "DONE" in last_msg:
            return {"messages": [{"role": "tool", "content": "Goal accomplished."}]}

        if not results:
            results.append("Warning: No valid tool parsed. Please carefully follow the <tool><name>...</name></tool> XML format.")
            
        return {"messages": [{"role": "tool", "content": "\n\n".join(results)}]}
        
    def should_continue(self, state: AgentState):
        if state["iterations"] >= self.max_iterations:
            state["status"] = "FAIL"
            return "end"
        
        last_msg = state["messages"][-1]
        content = last_msg.get("content", "") if isinstance(last_msg, dict) else getattr(last_msg, "content", "")
        
        # Stop if agent said DONE or goal accomplished
        if "DONE" in content or "Goal accomplished" in content:
            state["status"] = "SUCCESS"
            return "end"
        
        # Stop if the last message is from assistant with no tool tags (gave a direct answer)
        role = last_msg.get("role", "") if isinstance(last_msg, dict) else getattr(last_msg, "role", "")
        if role == "assistant" and "<tool>" not in content:
            state["status"] = "SUCCESS"
            return "end"
            
        return "continue"
        
    def run(self, task: str):
        initial_state = {
            "messages": [],
            "task": task,
            "iterations": 0,
            "status": "RUNNING"
        }
        
        try:
            # Use invoke with recursion_limit config to prevent LangGraph hitting its limit
            final_state = self.workflow.invoke(
                initial_state,
                config={"recursion_limit": self.max_iterations * 2 + 10}
            )
            return final_state
        except Exception as e:
            print(f"Agent Run Error: {e}")
            return {
                "messages": initial_state["messages"] + [{"role": "assistant", "content": f"Agent error: {str(e)}"}],
                "status": "ERROR",
                "iterations": initial_state["iterations"]
            }
