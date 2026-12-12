import subprocess
import webbrowser

# Deliberately small allow-list. Never accept arbitrary executable paths or shell text.
ACTIONS = {
    "open_notepad": ("Open Notepad", "Launch the Windows Notepad application."),
    "open_calculator": ("Open Calculator", "Launch the Windows Calculator application."),
    "open_browser": ("Open default browser", "Open a blank tab in your default browser."),
}

def execute_action(action_id: str) -> str:
    if action_id == "open_notepad":
        subprocess.Popen(["notepad.exe"], shell=False)
    elif action_id == "open_calculator":
        subprocess.Popen(["calc.exe"], shell=False)
    elif action_id == "open_browser":
        webbrowser.open_new_tab("about:blank")
    else:
        raise ValueError("Action is not allow-listed.")
    return "Action launched."
