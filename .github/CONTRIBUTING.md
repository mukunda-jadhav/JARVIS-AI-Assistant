# Contributing to JARVIS

Thank you for helping improve JARVIS. This is an experimental Windows-first desktop agent; reliability, privacy, accessibility, and safety matter more than adding flashy features.

## Before you start

- Read the project README and its safety/privacy notes.
- Search existing issues and pull requests before starting duplicate work.
- For substantial changes, open an issue first to discuss the design.
- Never commit API keys, tokens, personal data, screenshots, voice recordings, database files, or machine-specific configuration.
- Do not add arbitrary shell execution, hidden remote access, credential extraction, or unattended high-impact actions.

## Areas where help is especially welcome

- Offline wake-word detection (for example, evaluating openWakeWord) and local speech-to-text.
- Windows microphone lifecycle, device selection, and reliable wake phrase detection.
- Desktop control reliability, keyboard layouts, Unicode text entry, multiple monitors, and DPI scaling.
- Safety testing, prompt-injection defenses, approval UX, and emergency-stop behavior.
- Unit/integration tests using mocked desktop input; avoid tests that click or type on a contributor's real desktop.
- Accessibility, localization, packaging, documentation, and reproducible installation.

## Pull request expectations

1. Keep changes focused and explain the user problem they solve.
2. Describe architecture choices and trade-offs, especially for audio capture, network services, and permissions.
3. Add tests for new logic. Mock microphone, network, model, and desktop I/O where possible.
4. Run relevant checks locally and report exactly what was and was not tested.
5. Include screenshots only for UI changes and ensure they contain no private information.
6. Update README or security documentation when behavior or data flows change.

## Security and privacy

Do not include secrets in issues or pull requests. For a suspected vulnerability, use the repository's private GitHub security reporting feature if enabled. Do not publish exploit details before maintainers have had a chance to assess them.

## Design principles

- Explicit user consent before microphone capture and PC control.
- Visible state when listening, thinking, executing, or waiting for approval.
- A reliable, immediate way to stop control.
- Least privilege; no arbitrary commands from model output.
- Honest status reporting: never claim an action succeeded without observing its result.
- Prefer local/offline processing when practical, and document every external data flow.

## Code of conduct

Be respectful and constructive. Explain disagreements with evidence. Harassment, personal attacks, and discriminatory behavior are not acceptable.
