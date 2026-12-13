# JARVIS AI Assistant

Windows desktop AI companion built with Electron + React, Python/FastAPI, Gemini, and optional local Ollama.

## Quick start (Windows 10/11)

Requirements: Python 3.10+, Node.js 20+, PowerShell, and a Google AI Studio API key for Gemini.

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.`\setup.ps1
.`\start.ps1
```

Keep both terminal windows open. The backend listens on 127.0.0.1:8000.

Set these values in `backend/.env`:

```env
AI_PROVIDER=gemini
GEMINI_API_KEY=your_private_key
GEMINI_MODEL=gemini-3.8-flash
```

Create a key at https://aistudio.google.com/apikey. Never commit `backend/.env` or expose the key in the frontend. Gemini requests and screenshots used for PC control are sent to Google's Gemini API. Review Google's current model availability, quotas, and data-use terms for your account. Ollama remains available for ordinary local chat, but Gemini is currently required for visual computer control.

## Desktop control

1. Start JARVIS and select **ENABLE PC CONTROL**.
2. Describe a task in plain language, such as "Open Notepad and type a short note."
3. Gemini receives a screenshot, chooses a desktop action, and JARVIS executes it using the local mouse and keyboard.
4. JARVIS captures a new screenshot after each action and repeats until the task is complete.
5. Actions that Gemini marks as consequential—or whose intent indicates sending, submitting, deleting, sharing, purchasing, or accepting—pause for your approval.

**Emergency stop:** move the mouse to any corner of the primary display. PyAutoGUI's fail-safe remains enabled. You can also cancel an approval in the JARVIS window.

PC control uses Google's Gemini Computer Use capability with the desktop environment, screenshot feedback, and prompt-injection detection. Local input is handled by PyAutoGUI. It controls the primary display; multi-monitor support and high-DPI coordinate calibration need further testing. Keep the desktop visible and supervise it. Never use it for banking, payments, sensitive records, legal agreements, or other high-impact tasks. It will not solve CAPTCHAs or run shell/PowerShell commands. Computer Use can make mistakes; the user remains responsible for reviewing actions.

## Existing features

- Natural language chat using Gemini or optional Ollama.
- Local SQLite conversation history and clear-memory control.
- Voice input where supported by Electron/Chromium speech recognition.
- Spoken replies using system speech synthesis.
- Allow-listed app launch and screenshot actions with explicit approval.
- Experimental WhatsApp Web automation from a persistent local browser profile; QR login is performed by the user. This is UI automation, not the official WhatsApp API, and may break when WhatsApp changes its interface.

## Security

- Backend binds to loopback only; do not expose it to the LAN or internet.
- API keys stay in backend/.env.
- The model never receives arbitrary shell execution tools.
- Do not disable the emergency fail-safe.
- This is an experimental personal assistant, not hardened safety-critical software.

## Tests

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest
```
