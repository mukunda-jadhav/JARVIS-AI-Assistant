import React, { useCallback, useEffect, useRef, useState } from "react";

const API = "http://127.0.0.1:8000";
const WAKE_WORD = /\b(?:hey\s+)?jarvis\b[,.!? ]*/i;
const APPROVE = /^(approve|approved|yes|confirm|do it|go ahead|proceed)$/i;
const CANCEL = /^(cancel|deny|no|stop|don't|do not)$/i;

export default function App() {
  const [armed, setArmed] = useState(false);
  const [listening, setListening] = useState(false);
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState("JARVIS is standing by");
  const [messages, setMessages] = useState([]);
  const [pending, setPending] = useState(null);
  const recognitionRef = useRef(null);
  const handleSpeechRef = useRef(null);
  const armedRef = useRef(false);
  const busyRef = useRef(false);
  const awaitingCommandRef = useRef(false);
  const restartTimerRef = useRef(null);
  const endRef = useRef(null);

  useEffect(() => {
    fetch(API + "/health")
      .then(response => {
        if (!response.ok) throw new Error("Backend unavailable");
        setStatus("Ready · say “Hey JARVIS”");
      })
      .catch(() => setStatus("Backend unavailable · JARVIS is offline"));
    return () => {
      armedRef.current = false;
      clearTimeout(restartTimerRef.current);
      recognitionRef.current?.stop();
      window.speechSynthesis?.cancel();
    };
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, pending]);

  const speak = useCallback((text) => new Promise(resolve => {
    if (!("speechSynthesis" in window)) {
      resolve();
      return;
    }
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.lang = "en-IN";
    utterance.onend = resolve;
    utterance.onerror = resolve;
    window.speechSynthesis.speak(utterance);
  }), []);

  const startListening = useCallback(() => {
    if (!armedRef.current || busyRef.current) return;
    const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!Recognition) {
      setStatus("Speech recognition unavailable in this Electron build");
      setArmed(false);
      armedRef.current = false;
      return;
    }
    try {
      const recognition = new Recognition();
      recognitionRef.current = recognition;
      recognition.lang = "en-IN";
      recognition.continuous = true;
      recognition.interimResults = false;
      recognition.maxAlternatives = 1;
      recognition.onstart = () => {
        setListening(true);
        setStatus(awaitingCommandRef.current ? "Listening for your command…" : "Listening · say “Hey JARVIS”");
      };
      recognition.onresult = event => {
        for (let i = event.resultIndex; i < event.results.length; i++) {
          if (!event.results[i].isFinal) continue;
          const transcript = event.results[i][0]?.transcript?.trim();
          if (transcript) handleSpeechRef.current?.(transcript);
        }
      };
      recognition.onerror = event => {
        if (event.error === "not-allowed" || event.error === "service-not-allowed") {
          setStatus("Microphone permission denied");
          armedRef.current = false;
          setArmed(false);
        } else if (event.error !== "no-speech" && event.error !== "aborted") {
          setStatus("Voice service issue · retrying");
        }
      };
      recognition.onend = () => {
        // Ignore late events from a recognizer that has already been replaced.
        if (recognitionRef.current !== recognition) return;
        recognitionRef.current = null;
        setListening(false);
        if (armedRef.current && !busyRef.current) {
          clearTimeout(restartTimerRef.current);
          restartTimerRef.current = setTimeout(startListening, 500);
        }
      };
      recognition.start();
    } catch {
      setListening(false);
      if (armedRef.current) {
        clearTimeout(restartTimerRef.current);
        restartTimerRef.current = setTimeout(startListening, 1200);
      }
    }
  }, []);

  const resumeAfterSpeech = useCallback(async (reply) => {
    await speak(reply);
    if (armedRef.current) {
      busyRef.current = false;
      setBusy(false);
      setStatus("Listening · say “Hey JARVIS”");
      startListening();
    }
  }, [speak, startListening]);

  const handleSpeech = useCallback(async (transcript) => {
    if (busyRef.current || !armedRef.current) return;
    let command = transcript.trim();

    if (pending) {
      if (!APPROVE.test(command) && !CANCEL.test(command)) {
        setStatus("Say “approve” or “cancel” to review the pending action");
        return;
      }
      busyRef.current = true;
      setBusy(true);
      recognitionRef.current?.stop();
      setMessages(items => [...items, { role: "you", text: command }]);
      const item = pending;
      setPending(null);
      try {
        const response = await fetch(API + "/computer/approve", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ approval_id: item.approval_id, approved: APPROVE.test(command) })
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Approval failed");
        if (data.status === "approval_required") {
          setPending(data);
          const reply = "Another action needs your approval: " + (data.intent || data.action) + ". Say approve or cancel.";
          setMessages(items => [...items, { role: "jarvis", text: reply }]);
          await resumeAfterSpeech(reply);
        } else {
          const reply = data.message || (data.status === "cancelled" ? "Action cancelled." : "Action finished.");
          setMessages(items => [...items, { role: "jarvis", text: reply }]);
          await resumeAfterSpeech(reply);
        }
      } catch (error) {
        const reply = "I couldn't complete that approval: " + error.message;
        setMessages(items => [...items, { role: "jarvis", text: reply }]);
        await resumeAfterSpeech(reply);
      }
      return;
    }

    if (!awaitingCommandRef.current) {
      const wake = command.match(WAKE_WORD);
      if (!wake) return;
      command = command.slice(wake.index + wake[0].length).trim();
      awaitingCommandRef.current = true;
      if (!command) {
        busyRef.current = true;
        setBusy(true);
        recognitionRef.current?.stop();
        setMessages(items => [...items, { role: "jarvis", text: "Yes? I'm listening." }]);
        await resumeAfterSpeech("Yes? I'm listening.");
        return;
      }
    }

    if (!command) return;
    awaitingCommandRef.current = false;
    busyRef.current = true;
    setBusy(true);
    recognitionRef.current?.stop();
    setMessages(items => [...items, { role: "you", text: command }]);
    setStatus("Working on your request…");
    try {
      const response = await fetch(API + "/computer/task", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ goal: command })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "PC-control request failed");
      if (data.status === "approval_required") {
        setPending(data);
        const reply = "This action needs your approval: " + (data.intent || data.action) + ". Say approve or cancel.";
        setMessages(items => [...items, { role: "jarvis", text: reply }]);
        await resumeAfterSpeech(reply);
      } else {
        const reply = data.message || "Task finished.";
        setMessages(items => [...items, { role: "jarvis", text: reply }]);
        await resumeAfterSpeech(reply);
      }
    } catch (error) {
      const reply = "I couldn't complete that: " + error.message;
      setMessages(items => [...items, { role: "jarvis", text: reply }]);
      await resumeAfterSpeech(reply);
    }
  }, [pending, resumeAfterSpeech]);

  handleSpeechRef.current = handleSpeech;

  const toggleControl = () => {
    if (armedRef.current) {
      armedRef.current = false;
      awaitingCommandRef.current = false;
      busyRef.current = false;
      clearTimeout(restartTimerRef.current);
      recognitionRef.current?.stop();
      recognitionRef.current = null;
      window.speechSynthesis?.cancel();
      setArmed(false);
      setListening(false);
      setBusy(false);
      setPending(null);
      setStatus("PC control released · JARVIS is standing by");
      return;
    }
    armedRef.current = true;
    setArmed(true);
    setStatus("Starting microphone…");
    startListening();
  };

  return <main className="shell voice-shell">
    <header>
      <div className="brand"><div className="orb">J</div><div><h1>J.A.R.V.I.S.</h1><p>VOICE-CONTROLLED PERSONAL AI</p></div></div>
      <div className="status"><i />{status}</div>
    </header>
    <section className="hero">
      <span>YOUR DESKTOP. YOUR PERMISSION.</span>
      <h2>{armed ? "I'm listening." : "At your command."}</h2>
      <p>{armed ? "Say “Hey JARVIS” followed by a command." : "Give JARVIS permission to listen and control your PC."}</p>
      <button type="button" className={armed ? "control-button active" : "control-button"} onClick={toggleControl}>
        <span className="control-orb">{armed ? "Ⅱ" : "●"}</span>
        <strong>{armed ? "RELEASE PC CONTROL" : "GIVE JARVIS PC CONTROL"}</strong>
        <small>{armed ? (listening ? "MICROPHONE ACTIVE" : "RECONNECTING VOICE…") : "ONE BUTTON · VOICE ACTIVATION"}</small>
      </button>
      <div className="wake-hint">WAKE WORD <strong>“HEY JARVIS”</strong></div>
      <p className="privacy-note">When active, voice recognition listens for the wake phrase. Desktop screenshots are sent to Gemini for visual control. Press the button again to stop listening and release control.</p>
    </section>
    <section className="chat voice-transcript" aria-live="polite">
      {messages.slice(-8).map((message, index) => <div className={"message " + (message.role === "you" ? "user" : "assistant")} key={index}>
        <small>{message.role === "you" ? "YOU" : "JARVIS"}</small><p>{message.text}</p>
      </div>)}
      {busy && <div className="message assistant"><small>JARVIS</small><p className="typing">Working…</p></div>}
      {pending && <div className="approval voice-approval">
        <strong>VOICE APPROVAL REQUIRED</strong>
        <p>{pending.intent || pending.action}</p>
        <small>Say “approve” to continue or “cancel” to stop.</small>
      </div>}
      {!messages.length && !busy && <p className="empty-hint">{armed ? "Waiting for “Hey JARVIS”…" : "Your voice session will appear here."}</p>}
      <div ref={endRef} />
    </section>
    <footer>EXPERIMENTAL VOICE CONTROL · GEMINI COMPUTER USE · MOVE CURSOR TO A SCREEN CORNER FOR EMERGENCY STOP</footer>
  </main>;
}
