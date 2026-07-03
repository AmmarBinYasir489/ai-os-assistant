from planner import plan
from llm import ask_llm

from tools.cpu import get_cpu_usage
from tools.ram import get_memory
from tools.disk import get_disk_usage
from tools.process import get_top_processes


TOOLS = {
    "cpu": get_cpu_usage,
    "ram": get_memory,
    "disk": get_disk_usage,
    "process": get_top_processes
}


def run_tools(tool_list):
    results = {}

    for tool in tool_list:
        func = TOOLS.get(tool)

        if func:
            try:
                results[tool] = func()
            except Exception as e:
                results[tool] = {"error": str(e)}
        else:
            results[tool] = {"error": "Unknown tool"}

    return results


def build_analysis_prompt(user_query, tool_results):
        return f"""
        You are a system performance analyst.

        You MUST follow these rules:
        - Do NOT guess or assume unknown causes
        - Only use provided system data
        - If something is normal, say it is normal
        - Do NOT suggest HDD defragmentation (user has SSD)
        - Be precise and technical but simple

        User query:
        {user_query}

        System data:
        {tool_results}

        TASK:
        1. Identify if system is actually slow or not
        2. If slow, identify MOST LIKELY bottleneck
        3. If not slow, clearly say so
        4. Keep response short and factual
        """


def main():
    print("\nAI OS Assistant (type 'exit' to quit)\n")

    while True:
        user = input("You > ")

        if user.lower() in ["exit", "quit"]:
            break

        # STEP 1: PLAN
        plan_result = plan(user)
        tools = plan_result.get("tools", [])

        print(f"\n[Planner] Tools selected: {tools}")

        # STEP 2: EXECUTE TOOLS
        tool_results = run_tools(tools)

        print("\n[System Data]")
        for k, v in tool_results.items():
            print(f"{k}: {v}")

        # STEP 3: FINAL ANALYSIS
        prompt = build_analysis_prompt(user, tool_results)
        answer = ask_llm(prompt)

        print("\n[Assistant]")
        print(answer)
        print("\n" + "-" * 50)


if __name__ == "__main__":
    main()