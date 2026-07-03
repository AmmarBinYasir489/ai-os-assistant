from planner import plan
from llm import ask_llm
from system_prompt import PLANNER_PROMPT
from tools.cpu import get_cpu_usage
from tools.ram import get_memory
from tools.disk import get_disk_usage
from tools.process import get_top_processes

def plan(user_query: str):
    prompt = f"""
{PLANNER_PROMPT}

USER QUERY:
{user_query}
"""

    response = ask_llm(prompt)

    try:
        return json.loads(response)
    except:
        return {"tools": []}