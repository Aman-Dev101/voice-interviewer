from pathlib import Path
from llm import ask_with_tools, GRADER
from session import Session
from tools import make_tools

Q = "What is the difference between a list and a tuple in Python?"
CASES = [
    ("correct", "A list is mutable and a tuple is immutable. Use a tuple for fixed data "
                "or dictionary keys, and a list when items change.", 8, 10),
    ("misheard", "A list is mute able and a two pull is in mutable. Use a two pull for "
                 "fixed data or dick keys, and a list when items change.", 7, 10),
    ("incomplete", "A list can be changed.", 2, 6),
    ("wrong", "A tuple can be changed but a list cannot.", 1, 3),
    ("off topic", "I like playing cricket on weekends.", 1, 2),
]

rows, passed = [], 0
for name, answer, low, high in CASES:
    session = Session("Python", [{"question": Q, "answer": answer}])
    ask_with_tools(f"Score this answer with record_score.\nQ: {Q}\nA: {answer}",
                   GRADER + " Call record_score once.", [make_tools(session)[1]])
    score = session.turns[0].get("score")
    ok = score is not None and low <= score <= high
    passed += ok
    rows.append(f"| {name} | {score} | {low}-{high} | {'pass' if ok else 'FAIL'} |")

table = ("| Case | Score | Expected | Result |\n|---|---|---|---|\n" + "\n".join(rows)
         + f"\n\nPassed {passed}/{len(CASES)}\n")
print(table)
Path("eval_results.md").write_text(table)