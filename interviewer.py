from llm import ask_with_tools
from session import Session, PATH
from tools import make_tools
from recorder import record
from transcriber import transcribe
from speaker import speak


SYSTEM = ("You are a technical interviewer. Ask exactly one short, spoken-style "
          "question. No code blocks, markdown or answers.")
MAX_QUESTIONS = 5

def latest(session):
    if not session.turns:
        return "No answer yet; do not call record_score."
    t = session.turns[-1]
    return f"Score ONLY this latest answer with record_score:\nQ: {t['question']}\nA: {t['answer']}"

def next_question(session):
    return ask_with_tools(
        f"Topic: {session.topic}\nInterview so far:\n{session.history()}\n\n"
        f"{latest(session)}\n\nThen reply with only the next question: a follow-up if "
        "that answer was weak, otherwise a new one. For Python use get_question and "
        "repeat its question word for word.", SYSTEM, make_tools(session))
if __name__ == "__main__":
    session = Session.load()
    if session:
        print(f"Resuming your {session.topic} interview")
    else:
        session = Session(input("Topic (default Python): ").strip() or "Python")

    while True:
        if not session.turns or session.turns[-1]["answer"]:
            if len(session.turns) >= MAX_QUESTIONS:
                ask_with_tools(f"Call record_score for this answer:\n{session.history()}",
                               SYSTEM, make_tools(session))
                for i, t in enumerate(session.turns, 1):
                    print(f"Q{i}: {t.get('score', '-')}/10 {t.get('feedback', '')}")
                PATH.unlink(missing_ok=True)
                print("Interview complete")
                break
            session.turns.append({"question": next_question(session), "answer": None})
            session.save()
        print(f"\nQ{len(session.turns)}: {session.turns[-1]['question']}")
        speak(session.turns[-1]["question"].replace("`", "").replace("==", "double equals"))
        path = record()
        if path == "quit":
            break
        if path is None:
            continue
        answer = transcribe(path)
        print("You said:", answer)
        session.turns[-1]["answer"] = answer or None
        session.save()