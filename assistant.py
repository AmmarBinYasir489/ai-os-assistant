from llm import ask_llm


def main():
    print("=" * 50)
    print("AI OS Assistant")
    print("Type 'exit' to quit.")
    print("=" * 50)

    while True:
        user = input("\nYou > ")

        if user.lower() in ("exit", "quit"):
            break

        answer = ask_llm(user)

        print("\nAssistant >")
        print(answer)


if __name__ == "__main__":
    main()