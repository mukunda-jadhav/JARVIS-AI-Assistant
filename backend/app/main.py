import json
import re
import secrets
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from .ai import chat
from .actions import ACTIONS, execute_action
from .db import add_message, clear_messages, initialize, recent_messages
from .schemas import ChatRequest, ActionApproval

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize()
    yield

app = FastAPI(title="JARVIS Local Assistant", version="0.2.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=[
    "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False, allow_methods=["GET","POST","DELETE"],
    allow_headers=["Content-Type"])

pending: dict[str, tuple[str, float]] = {}

@app.middleware("http")
async def local_origin_guard(request: Request, call_next):
    origin = request.headers.get("origin")
    if origin and origin not in {"http://localhost:5173","http://127.0.0.1:5173"}:
        return JSONResponse(status_code=403, content={"detail":"Origin not allowed."})
    return await call_next(request)

@app.get("/health")
async def health():
    return {"status":"ok","mode":"local-first","version":"0.2.0"}

@app.get("/actions")
async def actions():
    return [{"id":k,"title":v[0],"description":v[1]} for k,v in ACTIONS.items()]

@app.get("/history")
async def history():
    return {"messages":recent_messages(100)}

@app.delete("/memory")
async def memory_clear():
    clear_messages()
    pending.clear()
    return {"status":"cleared"}

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    history_items = recent_messages(12)
    add_message("user", request.message)
    answer = await chat(request.message, history_items)
    match = re.search(r"<ACTION>\s*(\{.*?\})\s*</ACTION>", answer, re.DOTALL)
    action = None
    if match:
        answer = answer[:match.start()].strip()
        try:
            action_id = json.loads(match.group(1)).get("action")
            if action_id in ACTIONS:
                token = secrets.token_urlsafe(24)
                pending[token] = (action_id, time.time()+120)
                title, description = ACTIONS[action_id]
                action = {"action_id":token,"title":title,"description":description}
        except (ValueError, AttributeError, TypeError):
            pass
    add_message("assistant", answer)
    return {"reply":answer,"pending_action":action}

@app.post("/approve")
async def approve(request: ActionApproval):
    item = pending.pop(request.action_id, None)
    if not item or item[1] < time.time():
        raise HTTPException(status_code=404, detail="Approval expired or not found.")
    if not request.approved:
        return {"status":"cancelled"}
    try:
        return {"status":"executed","message":execute_action(item[0])}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
