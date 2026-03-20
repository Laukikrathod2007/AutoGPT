from config import config
from agent.agent import Agent

def run_execution_loop(task: str) -> dict:
    """
    Executes the autonomous reasoning loop for a given task.
    This orchestrates the initialization and running of the LangGraph agent.
    """
    print(f"Starting Execution Loop for Task: '{task}'")
    print(f"Max constraints: {config.MAX_ITERATIONS} iterations.")
    
    agent = Agent()
    final_state = agent.run(task)
    
    return {
        "status": final_state.get("status", "UNKNOWN"),
        "iterations": final_state.get("iterations", 0),
        "messages": final_state.get("messages", [])
    }
