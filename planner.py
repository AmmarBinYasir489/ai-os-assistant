import json
from llm import ask_llm
from system_prompt import PLANNER_PROMPT


def plan(user_query: str):
    prompt = f"""
{PLANNER_PROMPT}

USER QUERY:
{user_query}
"""

    response = ask_llm(prompt).strip()

    try:
        return json.loads(response)
    except Exception:
        return {"tools": []}