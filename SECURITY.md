# Security

- Keep the API bound to 127.0.0.1. Do not expose port 8000 publicly.
- Never commit real API keys or secrets.
- Do not add generic shell, PowerShell, CMD, or arbitrary executable endpoints.
- Keep actions narrowly allow-listed and individually confirmable.
- Treat model output as untrusted. The model is never the authorization layer.
- Review and test every new action, especially anything destructive.
- The MVP does not access credentials, delete files, edit the registry, or elevate privileges.
