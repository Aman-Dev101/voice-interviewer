from llm import ask

SYSTEM = ("You are a technical interviewer. Ask exactly one short, spoken-style "
          "question. No code blocks, markdown or answers.")

def next_question(topic, asked):
    return ask(f"Topic: {topic}. Already asked: {asked}. Ask a different question.", SYSTEM)

if __name__ == "__main__":
    topic = input("Topic (default Python): ").strip() or "Python"
    asked = []
    while len(asked) < 3:
        question = next_question(topic, asked)
        asked.append(question)
        print(f"\nQ{len(asked)}: {question}")
        answer = ""
        while not answer:
            answer = input("Your answer (or quit): ").strip()
        if answer.lower() == "quit":
            break