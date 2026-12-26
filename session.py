import json
from dataclasses import dataclass, field, asdict
from pathlib import Path

PATH = Path("session.json")

@dataclass
class Session:
    topic: str
    turns: list = field(default_factory=list)

    def save(self, path=PATH):
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(asdict(self)), encoding="utf-8")
        tmp.replace(path)

    @classmethod
    def load(cls, path=PATH):
        try:
            return cls(**json.loads(path.read_text(encoding="utf-8")))
        except (FileNotFoundError, json.JSONDecodeError, TypeError):
            return None

    def history(self):
        return "\n".join(f"Q: {t['question']}\nA: {t['answer']}" for t in self.turns)