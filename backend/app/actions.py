import os
import platform
import shutil
import subprocess
import webbrowser
from datetime import datetime
from pathlib import Path

ACTIONS = {
    "open_notepad": ("Open Notepad", "Launch Windows Notepad."),
    "open_calculator": ("Open Calculator", "Launch Windows Calculator."),
    "open_explorer": ("Open File Explorer", "Open File Explorer."),
    "open_task_manager": ("Open Task Manager", "Launch Windows Task Manager."),
    "open_settings": ("Open Settings", "Open Windows Settings."),
    "open_whatsapp": ("Open WhatsApp Web", "Open WhatsApp Web using the persistent JARVIS browser profile."),
    "whatsapp_send_message": ("Send WhatsApp message", "Send only after approval of the exact contact and message text."),
    "open_chrome": ("Open Google Chrome", "Launch Google Chrome."),
    "open_vscode": ("Open Visual Studio Code", "Launch Visual Studio Code."),
    "take_screenshot": ("Take full-screen screenshot", "Capture all monitors and open the screenshot."),
}

def _launch_executable(name: str, candidates: list[str]) -> str:
    executable = shutil.which(name)
    if executable:
        subprocess.Popen([executable], shell=False)
        return f"{name} launched."
    for candidate in candidates:
        if Path(candidate).exists():
            subprocess.Popen([candidate], shell=False)
            return f"{name} launched."
    raise RuntimeError(f"Could not find {name}. Install it or add it to PATH.")

def execute_action(action_id: str) -> str:
    if platform.system() != "Windows":
        raise RuntimeError("These actions are supported on Windows only.")
    if action_id not in ACTIONS:
        raise ValueError("Action is not allow-listed.")
    if action_id == "open_notepad":
        subprocess.Popen(["notepad.exe"], shell=False)
        return "Notepad launched."
    if action_id == "open_calculator":
        subprocess.Popen(["calc.exe"], shell=False)
        return "Calculator launched."
    if action_id == "open_explorer":
        subprocess.Popen(["explorer.exe"], shell=False)
        return "File Explorer launched."
    if action_id == "open_task_manager":
        subprocess.Popen(["taskmgr.exe"], shell=False)
        return "Task Manager launched."
    if action_id == "open_settings":
        os.startfile("ms-settings:")
        return "Windows Settings opened."
    if action_id == "open_whatsapp":
        try:
            os.startfile("whatsapp:")
            return "WhatsApp Desktop launch requested."
        except OSError:
            webbrowser.open("https://web.whatsapp.com")
            return "Opened WhatsApp Web in your default browser."
    if action_id == "open_chrome":
        candidates = [
            str(Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Google/Chrome/Application/chrome.exe"),
            str(Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / "Google/Chrome/Application/chrome.exe"),
            str(Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/Application/chrome.exe"),
        ]
        return _launch_executable("chrome", candidates)
    if action_id == "open_vscode":
        candidates = [
            str(Path(os.environ.get("LOCALAPPDATA", "")) / "Programs/Microsoft VS Code/Code.exe"),
            str(Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Microsoft VS Code/Code.exe"),
        ]
        return _launch_executable("code", candidates)
    if action_id == "take_screenshot":
        try:
            from PIL import ImageGrab
        except ImportError as exc:
            raise RuntimeError("Screenshot support is missing. Install Pillow.") from exc
        folder = Path.home() / "Pictures" / "JARVIS"
        folder.mkdir(parents=True, exist_ok=True)
        filename = "screenshot-" + datetime.now().strftime("%Y%m%d-%H%M%S") + ".png"
        destination = folder / filename
        image = ImageGrab.grab(all_screens=True)
        image.save(destination, "PNG")
        os.startfile(str(destination))
        return f"Screenshot saved and opened: {destination}"
    raise ValueError("Action is not allow-listed.")
