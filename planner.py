import json
import re
from llm import ask_llm
from prompts import PLANNER_PROMPT


DEFAULT_TOOLS = ["cpu", "ram", "disk", "process"]
ALL_TOOLS = DEFAULT_TOOLS + ["logs"]
VALID_TOOLS = set(ALL_TOOLS)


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

    tools = []
    if has_word(*performance_words):
        tools.extend(DEFAULT_TOOLS)
    if has_word("cpu", "processor"):
        tools.append("cpu")
    if has_word("ram", "memory"):
        tools.append("ram")
    if has_word("disk", "storage", "space"):
        tools.append("disk")
    if has_word("process", "processes", "app", "apps", "program", "programs"):
        tools.append("process")
    if has_word("log", "logs", "event", "events", "error", "errors", "warning", "warnings", "crash", "crashes"):
        tools.append("logs")

    return {"tools": list(dict.fromkeys(tools))}


def _merge_tools(planned_tools, fallback_tools):
    tools = [
        tool for tool in planned_tools
        if tool in VALID_TOOLS
    ]

    for tool in fallback_tools:
        if tool in VALID_TOOLS and tool not in tools:
            tools.append(tool)

    return {"tools": tools}


def plan(user_query: str):
    fallback = _heuristic_plan(user_query)
    if fallback["tools"]:
        return fallback

    prompt = f"""
{PLANNER_PROMPT}

USER QUERY:
{user_query}
"""

    response = ask_llm(prompt).strip()

    try:
        result = json.loads(response)
        return _merge_tools(result.get("tools", []), fallback["tools"])
    except Exception:
        match = re.search(r"\{.*\}", response, re.DOTALL)
        if match:
            try:
                result = json.loads(match.group(0))
                return _merge_tools(result.get("tools", []), fallback["tools"])
            except Exception:
                pass

        return fallback
