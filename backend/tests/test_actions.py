import pytest
from app.actions import ACTIONS, execute_action

def test_only_allowlisted_actions_exist():
    assert set(ACTIONS) == {
        "open_notepad", "open_calculator", "open_explorer",
        "open_task_manager", "open_settings"
    }

def test_unknown_action_is_rejected():
    with pytest.raises(ValueError):
        execute_action("run_arbitrary_command")
