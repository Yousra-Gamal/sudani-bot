"use client";

import { useEffect, useRef, useState } from "react";
import Image from "next/image";

type Msg = {
  role: "user" | "bot";
  text: string;
  turn?: number;
  animate?: boolean;
  rating?: "up" | "down";
};

const QUICK = ["كيف أعرف رصيدي؟", "باقات الإنترنت", "عايز أكلم موظف"];
const CALL_CENTER = "120";
const WHATSAPP = "0120120120"; // تأكدي من الأرقام من قاعدة بياناتكم

const newId = () => crypto.randomUUID();

function RobotIcon() {
  const c = "#1a1ad6";
  return (
    <svg
      width="64"
      height="64"
      viewBox="0 0 100 100"
      fill="none"
      stroke={c}
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <circle cx="50" cy="50" r="48" strokeWidth="1.6" />

      {/* الهوائي */}
      <circle cx="50" cy="15" r="2.6" />
      <line x1="50" y1="17.6" x2="50" y2="26" />

      {/* قوس السماعة */}
      <path d="M26.5 43 V40 Q26.5 26 50 26 Q73.5 26 73.5 40 V43" />

      {/* الرأس */}
      <rect x="30" y="34" width="40" height="30" rx="12" />

      {/* الأذنين */}
      <rect x="23" y="43" width="7" height="13" rx="3.5" />
      <rect x="70" y="43" width="7" height="13" rx="3.5" />

      {/* العيون */}
      <circle cx="41" cy="48" r="2.2" fill={c} stroke="none" />
      <circle cx="59" cy="48" r="2.2" fill={c} stroke="none" />

      {/* الابتسامة */}
      <path d="M43 55 Q50 60.5 57 55" />

      {/* المايك */}
      <path d="M73.5 56 V63 Q73.5 71 65 71 H58" />
      <circle cx="55" cy="71" r="2.4" />
    </svg>
  );
}

function Typewriter({ text, onTick }: { text: string; onTick: () => void }) {
  const [n, setN] = useState(0);

  useEffect(() => {
    if (n >= text.length) return;
    const t = setTimeout(() => setN((v) => Math.min(v + 2, text.length)), 20);
    return () => clearTimeout(t);
  }, [n, text]);

  useEffect(() => {
    onTick();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [n]);

  return <>{text.slice(0, n)}</>;
}

export default function Home() {
  const [messages, setMessages] = useState<Msg[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState<number | null>(null);
  const [ready, setReady] = useState(false);
  const endRef = useRef<HTMLDivElement>(null);
  const sessionRef = useRef("");

  const getSid = () => {
    return sessionRef.current;
  };

  const scrollDown = () =>
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });

  useEffect(() => {
    scrollDown();
  }, [messages, loading]);

  useEffect(() => {
    let cancelled = false;

    async function initializeChat() {
      try {
        let sid = localStorage.getItem("chat_session_id");

        if (!sid) {
          sid = newId();
          localStorage.setItem("chat_session_id", sid);
        }

        sessionRef.current = sid;

        const res = await fetch(
          `/api/chat/history?sessionId=${encodeURIComponent(sid)}`,
          { cache: "no-store" }
        );

        if (!res.ok) {
          throw new Error("Failed to load history");
        }

        const data = await res.json();

        if (!cancelled) {
          setMessages(data.messages ?? []);
        }

      } catch (error) {
        console.error("Chat initialization error:", error);

      } finally {
        if (!cancelled) {
          setReady(true);
        }
      }
    }

    initializeChat();

    return () => {
      cancelled = true;
    };
  }, []);
  
  async function send(text: string) {
    const q = text.trim();
    if (!q || loading || !ready) return;
    setMessages((m) => [...m, { role: "user", text: q }]);
    setInput("");
    setLoading(true);
    try {
      const res = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: q, sessionId: getSid() }),
      });
      const data = await res.json();
      setMessages((m) => [
        ...m,
        {
          role: "bot",
          text: data.reply ?? "حصل خطأ، جرب تاني.",
          turn: data.turn,
          animate: true,
        },
      ]);
    } catch {
      setMessages((m) => [
        ...m,
        { role: "bot", text: "في مشكلة في الاتصال، جرب تاني بعد شوية.", animate: true },
      ]);
    } finally {
      setLoading(false);
    }
  }

  async function copy(i: number) {
    try {
      await navigator.clipboard.writeText(messages[i].text);
      setCopied(i);
      setTimeout(() => setCopied(null), 1500);
    } catch {}
  }

  async function rate(i: number, rating: "up" | "down") {
    const m = messages[i];
    if (!m || m.rating || m.turn === undefined) return;
    setMessages((ms) => ms.map((x, j) => (j === i ? { ...x, rating } : x)));
    try {
      await fetch("/api/feedback", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sessionId: getSid(), rating, turn: m.turn }),
      });
    } catch {}
  }

  function newChat() {
    const sid = newId();

    sessionRef.current = sid;
    localStorage.setItem("chat_session_id", sid);

    setMessages([]);
    setInput("");
    setReady(true);
  }

  const composer = (
    <div className="composer-wrap">
      <form
        className="composer"
        onSubmit={(e) => {
          e.preventDefault();
          send(input);
        }}
      >
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="عندك سؤال محيرك؟! اسأل طوالي"
          aria-label="اكتب سؤالك"
          maxLength={500}
        />
        <button type="submit" disabled={loading ||  !ready ||!input.trim()} aria-label="إرسال">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
            <path d="M12 20V5M5 12l7-7 7 7" stroke="#fff" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </button>
      </form>

      <div className="quick">
        {QUICK.map((q) => (
          <button key={q} onClick={() => send(q)} disabled={loading || !ready}>
            {q}
          </button>
        ))}
      </div>

      <p className="note">
        مساعد آلي تجريبي، قد يخطئ المساعد في بعض الحالات.
      </p>
    </div>
  );

  return (
    <div className="frame">
      <div className="card">
        <header className="top">
          <Image src="/logo.png" alt="سوداني" width={200} height={64} priority style={{ height: "64px", width: "auto" }} />
          <div className="top-actions">
            <a href={`tel:${CALL_CENTER}`}>خدمة العملاء {CALL_CENTER}</a>
            <a href={`https://wa.me/249${WHATSAPP.slice(1)}`} target="_blank" rel="noreferrer">
              واتساب
            </a>
            {messages.length > 0 && (
              <button className="new-chat" onClick={newChat}>
                محادثة جديدة
              </button>
            )}
          </div>
        </header>

        {messages.length === 0 ? (
          <main className="hero">
            <div className="hero-title">
              <RobotIcon />
              <h1>المساعد الذكي لشركة سوداني</h1>
            </div>
            {composer}
          </main>
        ) : (
          <main className="chat">
            <div className="messages">
              {messages.map((m, i) => (
                <div key={i} className={`msg ${m.role}`}>
                  <div className={`bubble ${m.role}`}>
                    {m.role === "bot" && m.animate ? (
                      <Typewriter text={m.text} onTick={scrollDown} />
                    ) : (
                      m.text
                    )}
                  </div>
                  {m.role === "bot" && (
                    <div className="rate">
                      <button
                        className="copy-btn"
                        onClick={() => copy(i)}
                        aria-label="نسخ الرد"
                        title={copied === i ? "تم النسخ" : "نسخ"}
                      >
                        {copied === i ? (
                          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                            strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round">
                            <path d="M5 12.5l4.5 4.5L19 7.5" />
                          </svg>
                        ) : (
                          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor"
                            strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                            <rect x="9" y="9" width="11" height="11" rx="2.5" />
                            <path d="M5 15V6.5A2.5 2.5 0 0 1 7.5 4H15" />
                          </svg>
                        )}
                      </button>
                      {m.turn !== undefined && (
                        <>
                          <button
                            className={m.rating === "up" ? "on" : ""}
                            onClick={() => rate(i, "up")}
                            disabled={!!m.rating}
                            aria-label="مفيد"
                          >
                            👍
                          </button>
                          <button
                            className={m.rating === "down" ? "on" : ""}
                            onClick={() => rate(i, "down")}
                            disabled={!!m.rating}
                            aria-label="غير مفيد"
                          >
                            👎
                          </button>
                        </>
                      )}
                    </div>
                  )}
                </div>
              ))}
              {loading && (
                <div className="msg bot">
                  <div className="bubble bot loading">
                    جاري البحث في خدمات سوداني
                    <span className="dots"><i></i><i></i><i></i></span>
                  </div>
                </div>
              )}
              <div ref={endRef} />
            </div>
            {composer}
          </main>
        )}
      </div>
    </div>
  );
}