import json
import re
from llm import ask_llm
from prompts import PLANNER_PROMPT


DEFAULT_TOOLS = ["cpu", "ram", "disk", "process"]
VALID_TOOLS = set(DEFAULT_TOOLS)


def _heuristic_plan(user_query: str):
    query = user_query.lower()

    def has_word(*words):
        return any(
            re.search(rf"\b{re.escape(word)}\b", query)
            for word in words
        )

    performance_words = [
        "slow",
        "lag",
        "hang",
        "freeze",
        "processing",
        "performance",
    ]

    if has_word(*performance_words):
        return {"tools": DEFAULT_TOOLS}

    tools = []
    if has_word("cpu", "processor"):
        tools.append("cpu")
    if has_word("ram", "memory"):
        tools.append("ram")
    if has_word("disk", "storage", "space"):
        tools.append("disk")
    if has_word("process", "processes", "app", "apps", "program", "programs"):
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
