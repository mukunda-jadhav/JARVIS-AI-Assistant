# JARVIS AI Assistant

A permission-first Windows desktop assistant. This starter uses a local FastAPI backend, Electron + React UI, optional local Ollama model, and a small allow-list of PC actions.

## Requirements
- Windows 10/11, Python 3.10+, Node.js 20+
- Optional: install Ollama and pull qwen2.5:3b

## Start backend (PowerShell)
~~~
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
~~~

## Start desktop app (second terminal)
~~~
cd desktop
npm install
npm run dev
~~~

The desktop UI connects to 127.0.0.1:8000. Set AI_PROVIDER=ollama in backend/.env. Ollama runs the model locally; JARVIS does not send prompts to a cloud provider in this setup.

## Safety
The model can only suggest predefined actions. Every action requires the user to click Approve & run. There is no arbitrary shell execution, file deletion, registry editing, or privilege escalation. Keep the backend bound to localhost.

## Current MVP
- Text chat via local Ollama
- Browser speech input/output where supported
- Confirm-before-run actions: Notepad, Calculator, blank browser tab
- Local-first backend and desktop shell

See SECURITY.md before extending the action registry.
