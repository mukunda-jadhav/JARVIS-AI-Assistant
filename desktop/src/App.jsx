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
  const [status, setStatus] = useState("Connecting…");
  const endRef = useRef(null);

  useEffect(() => {
    fetch(API + "/health").then(async r => {
      if (!r.ok) throw new Error("Backend unavailable");
      setStatus("JARVIS backend connected");
      const h = await fetch(API + "/history").then(x => x.json());
      if (h.messages?.length) setMessages(h.messages.map(m => ({ role: m.role, text: m.content })));
    }).catch(() => setStatus("Start the local backend"));
  }, []);
  useEffect(() => endRef.current?.scrollIntoView({ behavior: "smooth" }), [messages, pending]);

  async function send(text = input) {
    const value = text.trim();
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

    // A new unrelated request cancels the old pending action before continuing.
    if (pending) await approve(false);

    setInput("");
    setBusy(true);
    setMessages(m => [...m, { role: "user", text: value }]);
    try {
      const res = await fetch(API + "/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: value })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Request failed");
      setMessages(m => [...m, { role: "assistant", text: data.reply }]);
      setPending(data.pending_action || null);
    } catch (e) {
      setMessages(m => [...m, { role: "assistant", text: "Connection error: " + e.message }]);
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
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) {
      alert("Speech recognition is unavailable here. Please type your message.");
      return;
    }
    const recognition = new Recognition();
    recognition.lang = "en-IN";
    recognition.interimResults = false;
    recognition.onresult = e => setInput(e.results[0][0].transcript);
    recognition.start();
  }

  return <main className="shell">
    <header>
      <div className="brand"><div className="orb">J</div><div><h1>J.A.R.V.I.S.</h1><p>PERSONAL AI INTERFACE</p></div></div>
      <div className="headerRight"><div className="status"><i />{status}</div><button className="clearMemory" onClick={clearMemory}>Clear memory</button></div>
    </header>
    <section className="hero"><span>PERSONAL AI SYSTEM</span><h2>At your command.</h2><p>Gemini intelligence. Your PC, your permissions.</p></section>
    <section className="chat">
      {messages.map((m, i) => <div className={"message " + m.role} key={i}><small>{m.role === "assistant" ? "JARVIS" : "YOU"}</small><p>{m.text}</p>{m.role === "assistant" && <button className="speak" onClick={() => speak(m.text)} title="Read aloud">▶</button>}</div>)}
      {busy && <div className="message assistant"><small>JARVIS</small><p className="typing">Thinking…</p></div>}
      {pending && <div className="approval"><div><strong>Permission required</strong><p>{pending.title} — {pending.description}</p>{pending.contact && <div className="messagePreview"><p><strong>To:</strong> {pending.contact}</p><p><strong>Message:</strong> {pending.message}</p></div>}<small>You can also type “yes” to approve or “no” to cancel.</small></div><div className="actions"><button onClick={() => approve(false)} className="deny">Cancel</button><button onClick={() => approve(true)} className="allow">Approve & run</button></div></div>}
      <div ref={endRef} />
    </section>
    <form className="composer" onSubmit={e => { e.preventDefault(); send(); }}>
      <button type="button" className="mic" onClick={listen} title="Voice input">🎙</button>
      <input value={input} onChange={e => setInput(e.target.value)} placeholder="Ask JARVIS anything…" />
      <button className="send" disabled={busy || !input.trim()}>Send ↑</button>
    </form>
    <footer>GEMINI AI • EXPLICIT APPROVAL • NO ARBITRARY COMMAND EXECUTION</footer>
  </main>;
}
