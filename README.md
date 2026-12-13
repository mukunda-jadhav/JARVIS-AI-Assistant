# JARVIS AI Assistant

An experimental, voice-first Windows desktop assistant. JARVIS listens for a wake phrase, understands spoken tasks, and can operate the local desktop through supervised visual computer control.

**Project status:** experimental community project. Contributions, security reviews, accessibility feedback, Windows testing, and alternative voice-engine implementations are welcome.

## Product experience

The desktop UI is intentionally voice-first:

1. Press the single **Give JARVIS PC Control** button to explicitly arm the microphone and desktop-control session.
2. Say **“Hey JARVIS”**, followed by a natural-language instruction. You can also say the wake phrase first and give the command after JARVIS responds.
3. JARVIS interprets the visible desktop, moves the cursor, clicks, types, scrolls, and verifies the result with follow-up screenshots.
4. If an action requires confirmation, JARVIS asks aloud. Say **“approve”** or **“cancel”**.
5. Press **Release PC Control** to stop microphone listening and end the session.

There is no text-command composer in the voice-first interface. The single control button is the user's explicit consent to activate voice listening and PC control.

## Current voice implementation and limitations

The current prototype uses Chromium's Web Speech recognition interface (SpeechRecognition / webkitSpeechRecognition) and system speech synthesis. Wake-word detection is performed against recognized speech using **“Hey JARVIS”**.

Important limitations:
- This is not yet a dedicated always-on, offline wake-word engine. Speech recognition availability, language support, network behavior, and accuracy depend on the Electron/Chromium environment and its speech service.
- The microphone is active only after the user presses the control button. Releasing control stops recognition.
- The prototype currently targets English (India) recognition (en-IN).
- Voice recognition and speech synthesis must be tested on supported Windows machines. A local engine such as openWakeWord plus an offline speech-to-text engine is a valuable community contribution.

## Desktop control architecture

- Electron + React desktop UI.
- Python + FastAPI local backend bound to loopback.
- Gemini Computer Use for screenshot-based visual reasoning.
- PyAutoGUI for local mouse and keyboard input.
- SQLite for local conversation history and settings.
- Gemini receives desktop screenshots and task context for visual control. Review Google's current API model availability, quotas, pricing, and data-use terms before use.

The control loop is: screenshot → model action → local input → new screenshot → model verification. The model is not given arbitrary shell or PowerShell execution. PyAutoGUI's emergency fail-safe remains enabled: move the pointer to a screen corner to stop input automation.

## Windows setup

Requirements: Windows 10/11, Python 3.10+, Node.js 20+, and a Google AI Studio API key for Gemini visual desktop control.

Use the repository's Windows setup and launch scripts. Configure the private Gemini key in backend/.env:

    AI_PROVIDER=gemini
    GEMINI_API_KEY=your_private_key
    GEMINI_MODEL=gemini-3.8-flash

Never commit backend/.env, API keys, personal screenshots, recordings, or logs containing private information.

## Safety and privacy

- The microphone is activated only after the user presses the explicit PC-control button.
- Press the same button again to stop voice recognition and release PC control.
- Voice approval is required for actions the model flags as consequential and actions detected as sending, submitting, deleting, sharing, purchasing, or accepting.
- Do not use this experimental assistant for banking, payments, financial transfers, authentication, passwords, OTPs, CAPTCHAs, legal agreements, or sensitive records.
- The model treats visible webpage and document content as untrusted input. This is defense-in-depth, not a guarantee against prompt injection.
- Desktop screenshots are sent to Google's Gemini API. Voice recognition may also use a Chromium speech service; consult the speech provider's terms and privacy behavior.
- Keep the desktop visible and supervise all actions. This project is not hardened safety-critical software.

## Community development

We want developers around the world to inspect the architecture, reproduce bugs, challenge safety assumptions, improve reliability, and propose better voice and desktop-control implementations.

Read CONTRIBUTING.md before opening a pull request. Good first areas:
- Offline wake-word detection and local speech-to-text.
- Robust Windows microphone permissions and device selection.
- Cross-monitor and high-DPI cursor coordinate calibration.
- Keyboard-layout and Unicode typing support.
- Automated tests with mocked computer I/O.
- Prompt-injection resistance, permission design, and security review.
- Accessibility, localization, packaging, and installation experience.

Please include your Windows version, hardware, reproduction steps, logs with secrets removed, and expected versus actual behavior when reporting a bug. Do not upload private screenshots or recordings without removing sensitive content.

## License and collaboration

Check the repository's LICENSE file for reuse terms. By contributing, you agree that your contribution may be distributed under the project's applicable license. Security issues should be reported privately using GitHub's security reporting feature when available, not posted with exploitable details in a public issue.
