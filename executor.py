from tool_registry import TOOLS


def execute_tools(tool_names):
    results = {}

    for tool in tool_names:
        func = TOOLS.get(tool)

        if func is None:
            results[tool] = {
                "error": "Unknown tool"
            }
            continue

        try:
            results[tool] = func()
        except Exception as e:
            results[tool] = {
                "error": str(e)
            }

    return results