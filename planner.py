import json
import re
from llm import ask_llm
from prompts import PLANNER_PROMPT


DEFAULT_TOOLS = ["cpu", "ram", "disk", "process"]
VALID_TOOLS = set(DEFAULT_TOOLS)


def _heuristic_plan(user_query: str):
    query = user_query.lower()

    performance_words = [
        "slow",
        "lag",
        "hang",
        "freeze",
        "processing",
        "performance",
    ]

    if any(word in query for word in performance_words):
        return {"tools": DEFAULT_TOOLS}

    tools = []
    if "cpu" in query or "processor" in query:
        tools.append("cpu")
    if "ram" in query or "memory" in query:
        tools.append("ram")
    if "disk" in query or "storage" in query or "space" in query:
        tools.append("disk")
    if "process" in query or "app" in query or "program" in query:
        tools.append("process")

    return {"tools": tools}


def plan(user_query: str):
    prompt = f"""
{PLANNER_PROMPT}

USER QUERY:
{user_query}
"""

    response = ask_llm(prompt).strip()

    fallback = _heuristic_plan(user_query)

    try:
        result = json.loads(response)
        tools = result.get("tools", [])
        tools = [tool for tool in tools if tool in VALID_TOOLS]

        if not tools and fallback["tools"]:
            return fallback

        return {"tools": tools}
    except Exception:
        match = re.search(r"\{.*\}", response, re.DOTALL)
        if match:
            try:
                result = json.loads(match.group(0))
                tools = result.get("tools", [])
                tools = [tool for tool in tools if tool in VALID_TOOLS]

                if not tools and fallback["tools"]:
                    return fallback

                return {"tools": tools}
            except Exception:
                pass

        return fallback
