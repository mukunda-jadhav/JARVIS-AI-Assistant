import React from "react";
import { useEffect, useRef, useState } from "react";

const API = "http://127.0.0.1:8000";

const isYes = value => /^(yes|y|yeah|yep|sure|confirm|approve|approved|do it|go ahead|proceed|okay|ok|run it|please do)( please)?[.! ]*$/i.test(value.trim());
const isNo = value => /^(no|n|nope|cancel|deny|stop|don't|do not|not now)( please)?[.! ]*$/i.test(value.trim());

export default function App() {
  const [messages, setMessages] = useState([{ role: "assistant", text: "JARVIS is online. How can I help?" }]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [pending, setPending] = useState(null);
  const [computerMode, setComputerMode] = useState(false);
  const [computerPending, setComputerPending] = useState(null);
  const [voiceMode, setVoiceMode] = useState(false);
  const [listening, setListening] = useState(false);
  const [status, setStatus] = useState("Connecting…");
  const recognitionRef = useRef(null);
  const endRef = useRef(null);

  useEffect(() => {
    fetch(API + "/health").then(async r => {
      if (!r.ok) throw new Error("Backend unavailable");
      setStatus("JARVIS backend connected");
      const h = await fetch(API + "/history").then(x => x.json());
      if (h.messages?.length) setMessages(h.messages.map(m => ({ role: m.role, text: m.content })));
    }).catch(() => setStatus("Start the local backend"));
  }, []);
  useEffect(() => endRef.current?.scrollIntoView({ behavior: "smooth" }), [messages, pending, computerPending]);

  async function send(text = input, options = {}) {
    const value = text.trim();
    const voiceReply = options.voice === true || voiceMode;
    if (!value || busy) return;

    // A typed yes/no answers the existing approval. Do not send it to the AI as a new chat.
    if (pending && isYes(value)) {
      setInput("");
      setMessages(m => [...m, { role: "user", text: value }]);
      await approve(true);
      return;
    }
    if (pending && isNo(value)) {
      setInput("");
      setMessages(m => [...m, { role: "user", text: value }]);
      await approve(false);
      return;
    }
    if (computerPending && isYes(value)) {
      setInput("");
      setMessages(m => [...m, { role: "user", text: value }]);
      await approveComputer(true);
      return;
    }
    if (computerPending && isNo(value)) {
      setInput("");
      setMessages(m => [...m, { role: "user", text: value }]);
      await approveComputer(false);
      return;
    }

    // A new unrelated request cancels the old pending action before continuing.
    if (pending) await approve(false);

    setInput("");
    setBusy(true);
    setMessages(m => [...m, { role: "user", text: value }]);
    try {
      if (computerMode) {
        const res = await fetch(API + "/computer/task", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ goal: value })
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || "PC-control request failed");
        if (data.status === "approval_required") {
          setComputerPending(data);
          const reply = "I've prepared the next PC action. Please review the requested action before I continue.";
          setMessages(m => [...m, { role: "assistant", text: reply }]);
          if (voiceReply) speak(reply);
        } else {
          const reply = data.message || "PC task finished.";
          setMessages(m => [...m, { role: "assistant", text: reply }]);
          if (voiceReply) speak(reply);
        }
        return;
      }
      const res = await fetch(API + "/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: value })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Request failed");
      setMessages(m => [...m, { role: "assistant", text: data.reply }]);
      setPending(data.pending_action || null);
      if (voiceReply) speak(data.reply);
    } catch (e) {
      const errorText = "Connection error: " + e.message;
      setMessages(m => [...m, { role: "assistant", text: errorText }]);
      if (voiceReply) speak(errorText);
    } finally {
      setBusy(false);
    }
  }

  async function approve(approved) {
    if (!pending) return;
    const item = pending;
    setPending(null);
    try {
      const res = await fetch(API + "/approve", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ action_id: item.action_id, approved })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Approval request failed");
      setMessages(m => [...m, {
        role: "assistant",
        text: data.status === "executed"
          ? item.title + ": " + data.message
          : "Action cancelled."
      }]);
    } catch (e) {
      setMessages(m => [...m, { role: "assistant", text: "Could not process approval: " + e.message }]);
    }
  }

  async function approveComputer(approved) {
    if (!computerPending) return;
    const item = computerPending;
    setComputerPending(null);
    setBusy(true);
    try {
      const res = await fetch(API + "/computer/approve", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ approval_id: item.approval_id, approved })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "PC approval failed");
      if (data.status === "approval_required") {
        setComputerPending(data);
        setMessages(m => [...m, { role: "assistant", text: "Next step needs your approval: " + (data.intent || data.action) }]);
      } else {
        setMessages(m => [...m, { role: "assistant", text: data.message || "PC task finished." }]);
      }
    } catch (e) {
      setMessages(m => [...m, { role: "assistant", text: "PC control error: " + e.message }]);
    } finally {
      setBusy(false);
    }
  }

  async function clearMemory() {
    if (!window.confirm("Delete JARVIS conversation memory stored on this PC?")) return;
    try {
      await fetch(API + "/memory", { method: "DELETE" });
      setMessages([{ role: "assistant", text: "Local conversation memory cleared." }]);
      setPending(null);
    } catch {
      alert("Could not clear local memory. Is the backend running?");
    }
  }

  function speak(text) {
    if ("speechSynthesis" in window) {
      speechSynthesis.cancel();
      speechSynthesis.speak(new SpeechSynthesisUtterance(text));
    }
  }

  function listen() {
    if (listening) {
      recognitionRef.current?.stop();
      setListening(false);
      return;
    }
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) {
      alert("Speech recognition is unavailable in this Electron build. Please type your command.");
      return;
    }
    const recognition = new Recognition();
    recognitionRef.current = recognition;
    recognition.lang = "en-IN";
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    recognition.onstart = () => setListening(true);
    recognition.onresult = event => {
      const transcript = event.results?.[0]?.[0]?.transcript?.trim();
      if (transcript) {
        setInput(transcript);
        send(transcript, { voice: true });
      }
    };
    recognition.onerror = event => {
      setListening(false);
      if (event.error !== "no-speech" && event.error !== "aborted") {
        setMessages(m => [...m, { role: "assistant", text: "Microphone error: " + event.error }]);
      }
    };
    recognition.onend = () => {
      setListening(false);
      recognitionRef.current = null;
    };
    try {
      recognition.start();
    } catch (error) {
      setListening(false);
      setMessages(m => [...m, { role: "assistant", text: "Could not start microphone: " + error.message }]);
    }
  }

  return <main className="shell">
    <header>
      <div className="brand"><div className="orb">J</div><div><h1>J.A.R.V.I.S.</h1><p>PERSONAL AI INTERFACE</p></div></div>
      <div className="headerRight"><div className="status"><i />{status}</div><button className="clearMemory" onClick={clearMemory}>Clear memory</button></div>
    </header>
    <section className="hero"><span>PERSONAL AI SYSTEM</span><h2>At your command.</h2><p>Gemini intelligence. Your PC, your permissions.</p><button type="button" className={computerMode ? "allow" : "clearMemory"} onClick={() => setComputerMode(v => !v)}>{computerMode ? "PC CONTROL: ON" : "ENABLE PC CONTROL"}</button>{" "}
      <button type="button" className={voiceMode ? "allow" : "clearMemory"} onClick={() => setVoiceMode(v => !v)}>{voiceMode ? "VOICE MODE: ON" : "VOICE MODE: OFF"}</button>
      <small>Voice mode speaks JARVIS replies. Tap the microphone and speak a command; with PC CONTROL on, it can operate the desktop.</small></section>
    <section className="chat">
      {messages.map((m, i) => <div className={"message " + m.role} key={i}><small>{m.role === "assistant" ? "JARVIS" : "YOU"}</small><p>{m.text}</p>{m.role === "assistant" && <button className="speak" onClick={() => speak(m.text)} title="Read aloud">▶</button>}</div>)}
      {busy && <div className="message assistant"><small>JARVIS</small><p className="typing">Thinking…</p></div>}
      {computerPending && <div className="approval"><div><strong>PC action needs approval</strong><p>{computerPending.intent || computerPending.action}</p><small>Approve only if this is the action you want. Move the mouse to a screen corner for emergency stop.</small></div><div className="actions"><button onClick={() => approveComputer(false)} className="deny">Cancel</button><button onClick={() => approveComputer(true)} className="allow">Approve & continue</button></div></div>}
      {pending && <div className="approval"><div><strong>Permission required</strong><p>{pending.title} — {pending.description}</p>{pending.contact && <div className="messagePreview"><p><strong>To:</strong> {pending.contact}</p><p><strong>Message:</strong> {pending.message}</p></div>}<small>You can also type “yes” to approve or “no” to cancel.</small></div><div className="actions"><button onClick={() => approve(false)} className="deny">Cancel</button><button onClick={() => approve(true)} className="allow">Approve & run</button></div></div>}
      <div ref={endRef} />
    </section>
    <form className="composer" onSubmit={e => { e.preventDefault(); send(); }}>
      <button type="button" className={listening ? "allow mic" : "mic"} onClick={listen} title={listening ? "Stop listening" : "Speak a command"}>{listening ? "Listening…" : "🎙"}</button>
      <input value={input} onChange={e => setInput(e.target.value)} placeholder={computerMode ? "Tell JARVIS what to do on your PC…" : "Ask JARVIS anything…"} />
      <button className="send" disabled={busy || !input.trim()}>Send ↑</button>
    </form>
    <footer>GEMINI AI • SUPERVISED DESKTOP CONTROL • EMERGENCY STOP ENABLED</footer>
  </main>;
}
