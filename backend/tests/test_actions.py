from app import actions


def test_only_allowlisted_actions_exist():
    assert set(actions.ACTIONS) == {
        "open_notepad", "open_calculator", "open_explorer",
        "open_task_manager", "open_settings",
        "open_whatsapp", "whatsapp_send_message", "open_chrome", "open_vscode",
        "take_screenshot"
    }


def test_unknown_action_is_rejected(monkeypatch):
    monkeypatch.setattr(actions.platform, "system", lambda: "Windows")
    try:
        actions.execute_action("run_arbitrary_command")
        assert False, "Unknown action should be rejected"
    except ValueError:
        pass


def test_notepad_launch_uses_no_shell(monkeypatch):
    monkeypatch.setattr(actions.platform, "system", lambda: "Windows")
    calls = []
    monkeypatch.setattr(
        actions.subprocess, "Popen",
        lambda command, shell: calls.append((command, shell))
    )
    assert actions.execute_action("open_notepad") == "Notepad launched."
    assert calls == [(["notepad.exe"], False)]
