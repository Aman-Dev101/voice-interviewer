import random

BANK = {
    "easy": ["What is the difference between a list and a tuple?",
             "What does a dictionary key need to be?"],
    "medium": ["How do generators save memory?", "What is a decorator used for?"],
    "hard": ["What is the GIL and when does it matter?",
             "How does Python manage memory?"],
}

def make_tools(session):
    def get_question(difficulty: str) -> dict:
        """Get an unused Python question. difficulty: easy, medium or hard."""
        asked = {t["question"] for t in session.turns}
        unused = [q for q in BANK.get(difficulty, []) if q not in asked]
        return {"question": random.choice(unused)} if unused else {"error": "none left, write your own"}

    def record_score(score: int, feedback: str) -> dict:
        """Record a score from 1 to 10 and short feedback for the last answer."""
        answered = [t for t in session.turns if t["answer"]]
        if not answered or not 1 <= int(score) <= 10:
            return {"error": "no answer yet or score out of range"}
        answered[-1].update(score=int(score), feedback=feedback)
        return {"saved": True}

    return [get_question, record_score]