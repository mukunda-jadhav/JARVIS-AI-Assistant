from app import db

def test_memory_round_trip_and_clear(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "memory.sqlite3")
    db.initialize()
    db.add_message("user", "Hello JARVIS")
    assert db.recent_messages(5) == [{"role": "user", "content": "Hello JARVIS"}]
    db.clear_messages()
    assert db.recent_messages(5) == []
