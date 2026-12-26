from session import Session
from tools import make_tools

def test_session_saves_and_loads(tmp_path):
    path = tmp_path / "s.json"
    Session("Python", [{"question": "q", "answer": "a"}]).save(path)
    assert Session.load(path).turns[0]["answer"] == "a"

def test_broken_session_file_is_ignored(tmp_path):
    path = tmp_path / "s.json"
    path.write_text("{broken")
    assert Session.load(path) is None

def test_score_validation():
    session = Session("Python", [{"question": "q", "answer": "a"}])
    record_score = make_tools(session)[1]
    assert "error" in record_score(99, "too high")
    assert record_score(7, "good") == {"saved": True}
    assert session.turns[0]["score"] == 7