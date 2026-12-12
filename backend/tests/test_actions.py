import pytest
from app import actions

def test_only_allowlisted_actions_exist():
    assert set(actions.ACTIONS) == {
        "open_notepad", "open_calculator", "open_explorer",
        "open_task_manager", "open_settings"
    }

def test_unknown_action_is_rejected(monkeypatch):
    monkeypatch.setattr(actions.platform, "system", lambda: "Windows")
    with pytest.raises(ValueError):
        actions.execute_action("run_arbitrary_command")

def test_allowlisted_action_uses_no_shell(monkeypatch):
    monkeypatch.setattr(actions.platform, "system", lambda: "Windows")
    calls = []
    monkeypatch.setattr(actions.subprocess, "Popen", lambda command, shell: calls.append((command, shell)))
    assert actions.execute_action("open_notepad") == "Action launched."
    assert calls == [(["notepad.exe"], False)]
