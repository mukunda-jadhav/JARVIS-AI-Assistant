import platform
import subprocess

ACTIONS = {
    "open_notepad": ("Open Notepad", "Launch Windows Notepad."),
    "open_calculator": ("Open Calculator", "Launch Windows Calculator."),
    "open_explorer": ("Open File Explorer", "Open File Explorer at This PC."),
    "open_task_manager": ("Open Task Manager", "Launch Windows Task Manager."),
    "open_settings": ("Open Windows Settings", "Open Windows Settings."),
}

def execute_action(action_id: str) -> str:
    if platform.system() != "Windows":
        raise RuntimeError("These actions are supported on Windows only.")
    commands = {
        "open_notepad": ["notepad.exe"],
        "open_calculator": ["calc.exe"],
        "open_explorer": ["explorer.exe"],
        "open_task_manager": ["taskmgr.exe"],
        "open_settings": ["cmd.exe", "/c", "start", "", "ms-settings:"],
    }
    command = commands.get(action_id)
    if command is None or action_id not in ACTIONS:
        raise ValueError("Action is not allow-listed.")
    subprocess.Popen(command, shell=False)
    return "Action launched."
