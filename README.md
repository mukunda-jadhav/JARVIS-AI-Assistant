# JARVIS AI Assistant

A Windows desktop assistant built with Python/FastAPI, Electron + React, SQLite memory, and Google Gemini (with optional local Ollama support).

## Quick start (Windows 10/11)

Requirements: Python 3.10+, Node.js 20+, PowerShell, and a Google AI Studio API key for Gemini. Ollama is optional.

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

Before launching, open backend/.env and set AI_PROVIDER=gemini, GEMINI_API_KEY to your private Google AI Studio key, and GEMINI_MODEL=gemini-3.8-flash. Get a key at https://aistudio.google.com/apikey. Never commit backend/.env or expose the key in the desktop frontend. Gemini requests are sent to Google's API; switch AI_PROVIDER=ollama to use the local model instead. Check Google's current model availability, free-tier limits, and data-use terms for your account.\n\n## Manual setup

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

- Chat using Google Gemini (gemini-3.8-flash by default), or optional local Ollama (qwen2.5:3b). Gemini prompts are sent to Google's API; Ollama prompts stay on the PC.
- Conversation history stored locally in SQLite and restored when the app starts.
- Clear-memory button to delete saved conversation history.
- Voice input through browser speech recognition where supported.
- Spoken replies through system speech synthesis.
- Confirm-before-run Windows actions: Notepad, Calculator, File Explorer, Task Manager, Settings, Chrome, VS Code, screenshots, and WhatsApp Web.
- WhatsApp Web automation uses a persistent local Chromium profile. Run ` .\\setup.ps1 ` to install Playwright and Chromium, ask JARVIS to open WhatsApp, then scan the QR code yourself.
- JARVIS can prepare a WhatsApp message and displays the exact contact and message for approval before sending. It can also read recent visible messages when explicitly requested.
- WhatsApp automation is browser UI automation, not an official WhatsApp API; interface changes may temporarily break it. Your WhatsApp session remains in `backend/data/whatsapp-profile` and is excluded from Git.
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
