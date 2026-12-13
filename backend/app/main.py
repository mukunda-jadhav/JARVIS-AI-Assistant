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
from .whatsapp import open_whatsapp, read_chat, send_message, whatsapp_status
from .db import add_message, clear_messages, initialize, recent_messages
from .schemas import ChatRequest, ActionApproval, ComputerTaskRequest, ComputerApproval
from . import computer

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize()
    yield

app = FastAPI(title="JARVIS Local Assistant", version="0.3.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=[
    "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False, allow_methods=["GET","POST","DELETE"],
    allow_headers=["Content-Type"])

pending: dict[str, tuple[dict, float]] = {}

@app.middleware("http")
async def local_origin_guard(request: Request, call_next):
    origin = request.headers.get("origin")
    if origin and origin not in {"http://localhost:5173","http://127.0.0.1:5173"}:
        return JSONResponse(status_code=403, content={"detail":"Origin not allowed."})
    return await call_next(request)

@app.get("/health")
async def health():
    return {"status":"ok","mode":"local-first","version":"0.3.0","computer_control":"gemini-desktop"}

@app.get("/actions")
async def actions():
    return [{"id":k,"title":v[0],"description":v[1]} for k,v in ACTIONS.items()]

@app.post("/computer/task")
async def computer_task(request: ComputerTaskRequest):
    try:
        result = await computer.start_task(request.goal)
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.post("/computer/approve")
async def computer_approve(request: ComputerApproval):
    try:
        return await computer.approve_task(request.approval_id, request.approved)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.get("/whatsapp/status")
async def whatsapp_status_endpoint():
    try:
        return await whatsapp_status()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.post("/whatsapp/open")
async def whatsapp_open_endpoint():
    try:
        await open_whatsapp()
        return {"status": "opened", "message": "WhatsApp Web opened. Scan the QR code if prompted."}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

@app.post("/whatsapp/read")
async def whatsapp_read_endpoint(request: Request):
    body = await request.json()
    try:
        return await read_chat(body.get("contact", ""), body.get("limit", 20))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@app.get("/history")
async def history():
    return {"messages":recent_messages(100)}

@app.delete("/memory")
async def memory_clear():
    clear_messages()
    pending.clear()
    computer.pending_tasks.clear()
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
            action_data = json.loads(match.group(1))
            action_id = action_data.get("action")
            if action_id in ACTIONS:
                details = {"action": action_id}
                if action_id == "whatsapp_send_message":
                    contact = action_data.get("contact")
                    message = action_data.get("message")
                    if not isinstance(contact, str) or not contact.strip() or len(contact) > 120:
                        raise ValueError("Invalid WhatsApp recipient.")
                    if not isinstance(message, str) or not message.strip() or len(message) > 4000:
                        raise ValueError("Invalid WhatsApp message.")
                    details.update({"contact": contact.strip(), "message": message})
                token = secrets.token_urlsafe(24)
                pending[token] = (details, time.time()+120)
                title, description = ACTIONS[action_id]
                action = {"action_id":token,"title":title,"description":description}
                if action_id == "whatsapp_send_message":
                    action.update({"contact": details["contact"], "message": details["message"]})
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
        details = item[0]
        if details["action"] == "open_whatsapp":
            await open_whatsapp()
            result = "WhatsApp Web opened. Scan the QR code if prompted."
        elif details["action"] == "whatsapp_send_message":
            result = await send_message(details["contact"], details["message"])
        else:
            result = execute_action(details["action"])
        return {"status":"executed","message":result}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
