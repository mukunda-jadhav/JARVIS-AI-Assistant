# JARVIS AI Assistant

A local-first Windows desktop assistant built with Python/FastAPI, Electron + React, SQLite memory, and Ollama.

## Quick start (Windows 10/11)

Requirements: Python 3.10+, Node.js 20+, and PowerShell. Install [Ollama](https://ollama.com/) for local AI.

1. Clone this repository.
2. Open PowerShell in the repository folder.
3. Run:

~~~powershell
Set-ExecutionPolicy -Scope Process Bypass
.\setup.ps1
~~~

4. Start JARVIS:

~~~powershell
.\start.ps1
~~~

Keep both opened terminal windows running. The desktop app uses the local backend at 127.0.0.1:8000.

## Manual setup

Backend:
~~~powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
ollama pull qwen2.5:3b
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
~~~

Desktop (second terminal):
~~~powershell
cd desktop
npm install
npm run dev
~~~

## Features in this version

- Local chat using Ollama (qwen2.5:3b default); prompts are not sent to a cloud AI provider.
- Conversation history stored locally in SQLite and restored when the app starts.
- Clear-memory button to delete saved conversation history.
- Voice input through browser speech recognition where supported.
- Spoken replies through system speech synthesis.
- Confirm-before-run Windows actions: Notepad, Calculator, File Explorer, Task Manager, and Settings.
- Single-use action approvals expire after two minutes.
- No arbitrary shell command endpoint.

## Tests

~~~powershell
cd backend
..\backend\.venv\Scripts\python.exe -m pytest
~~~

## Security notes

- The backend binds to loopback (127.0.0.1); do not expose it to the internet or LAN.
- Model output is untrusted. Only hard-coded actions are executable, and each requires explicit approval.
- Do not add generic shell/PowerShell execution, credential access, destructive file operations, or privilege escalation.
- Browser speech recognition availability depends on the Chromium/Electron build and OS speech services.
- This is an actively developed MVP, not a hardened production security product.

## Roadmap

- Offline speech-to-text and local neural TTS
- More reliable structured tool calling and user-defined permissions
- Safe file search and window/app control
- Local settings, audit log, packaging, installer, and automated release tests
