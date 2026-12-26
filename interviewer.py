from llm import ask
from session import Session, PATH

SYSTEM = ("You are a technical interviewer. Ask exactly one short, spoken-style "
          "question. No code blocks, markdown or answers.")
MAX_QUESTIONS = 5

def next_question(session):
    return ask(f"Topic: {session.topic}\nInterview so far:\n{session.history()}\n"
               "If the last answer was vague or wrong, ask one follow-up about it. "
               "Otherwise ask about something new.", SYSTEM)

if __name__ == "__main__":
    session = Session.load()
    if session:
        print(f"Resuming your {session.topic} interview")
    else:
        session = Session(input("Topic (default Python): ").strip() or "Python")

    while True:
        if not session.turns or session.turns[-1]["answer"]:
            if len(session.turns) >= MAX_QUESTIONS:
                PATH.unlink(missing_ok=True)
                print("Interview complete")
                break
            session.turns.append({"question": next_question(session), "answer": None})
            session.save()
        print(f"\nQ{len(session.turns)}: {session.turns[-1]['question']}")
        answer = input("Your answer (or quit): ").strip()
        if answer.lower() == "quit":
            break
        session.turns[-1]["answer"] = answer or None
        session.save()