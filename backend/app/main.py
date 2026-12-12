import json
import re
import secrets
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .ai import chat
from .actions import ACTIONS, execute_action
from .schemas import ChatRequest, ActionApproval

app = FastAPI(title="JARVIS Local Assistant", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

pending: dict[str, str] = {}

@app.get("/health")
async def health():
    return {"status": "ok", "mode": "local-first"}

@app.get("/actions")
async def actions():
    return [{"id": key, "title": value[0], "description": value[1]} for key, value in ACTIONS.items()]

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    answer = await chat(request.message)
    match = re.search(r"<ACTION>\s*(\{.*?\})\s*</ACTION>", answer, re.DOTALL)
    action = None
    if match:
        answer = answer[:match.start()].strip()
        try:
            action_id = json.loads(match.group(1)).get("action")
            if action_id in ACTIONS:
                token = secrets.token_urlsafe(18)
                pending[token] = action_id
                title, description = ACTIONS[action_id]
                action = {"action_id": token, "title": title, "description": description}
        except (ValueError, AttributeError):
            pass
    return {"reply": answer, "pending_action": action}

@app.post("/approve")
async def approve(request: ActionApproval):
    action_id = pending.pop(request.action_id, None)
    if not action_id:
        raise HTTPException(status_code=404, detail="Approval expired or not found.")
    if not request.approved:
        return {"status": "cancelled"}
    try:
        return {"status": "executed", "message": execute_action(action_id)}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
