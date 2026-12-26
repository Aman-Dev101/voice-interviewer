from datetime import datetime
from pathlib import Path
from llm import ask

def build_report(session):
    scores = [t["score"] for t in session.turns if "score" in t]
    average = sum(scores) / len(scores) if scores else 0
    details = "\n".join(f"Q: {t['question']}\nA: {t['answer']}\nScore: {t.get('score')}"
                        for t in session.turns)
    try:
        summary = ask("Give short plain-text strengths, weak areas and a 3-step study "
                      f"plan for this interview:\n{details}")
    except Exception as e:
        summary = f"Summary unavailable ({type(e).__name__})"
    report = f"Average score: {average:.1f}/10\n\n{summary}"
    Path("reports").mkdir(exist_ok=True)
    name = f"reports/{datetime.now():%Y%m%d-%H%M%S}.md"
    Path(name).write_text(f"{report}\n\n## Transcript\n{details}\n", encoding="utf-8")
    return report