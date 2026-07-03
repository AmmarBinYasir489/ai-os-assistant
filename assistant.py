from planner import plan
from llm import ask_llm

from executor import execute_tools
from formatter import format_diagnosis, format_system_data
from system.info import get_system_info
from system.analyzer import analyze
from prompts import ANALYSIS_PROMPT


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
        tool_results = execute_tools(tools)

        # STEP 3: FORMAT DATA
        formatted_metrics = format_system_data(tool_results)

        print("\n[System Data]")
        print(formatted_metrics or "No system metrics collected.")

        # STEP 4: SYSTEM INFO (static context)
        system_info = get_system_info()

        # STEP 5: SYSTEM INTELLIGENCE ANALYSIS
        diagnosis = analyze(tool_results)

        print("\n[Intelligence]")
        print(format_diagnosis(diagnosis))

        # STEP 6: BUILD FINAL PROMPT
        prompt = ANALYSIS_PROMPT.format(
            question=user,
            system_info=system_info,
            metrics=formatted_metrics,
            observations=format_diagnosis(diagnosis),
        )

        # STEP 7: LLM RESPONSE
        answer = ask_llm(prompt)

        print("\n[Assistant]")
        print(answer)
        print("\n" + "-" * 50)


if __name__ == "__main__":
    main()
