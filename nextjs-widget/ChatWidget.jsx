"use client";

import { useState, useRef, useEffect } from "react";
import styles from "./ChatWidget.module.css";

/**
 * Dental chatbot widget — React port of widget/chat-widget.js
 *
 * Usage (App Router):
 *   // app/layout.tsx
 *   import ChatWidget from "@/components/ChatWidget";
 *   ...
 *   <body>
 *     {children}
 *     <ChatWidget
 *       backendUrl={process.env.NEXT_PUBLIC_CHATBOT_BACKEND_URL}
 *       label="Chat with us"
 *     />
 *   </body>
 *
 * The FastAPI backend itself needs NO changes — it's framework-agnostic.
 * Just make sure ALLOWED_ORIGIN in the backend's .env matches your new
 * Next.js site's domain (e.g. https://yourdomain.com), and that
 * NEXT_PUBLIC_CHATBOT_BACKEND_URL points at "<your-backend>/api".
 */
export default function ChatWidget({
  backendUrl = process.env.NEXT_PUBLIC_CHATBOT_BACKEND_URL || "http://localhost:3001/api",
  label = "Chat with us",
}) {
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const historyRef = useRef([]); // mirrors the plain-JS `history` array, not shown in the UI
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isTyping]);

  function toggleOpen() {
    setIsOpen((open) => {
      const next = !open;
      if (next && messages.length === 0) {
        setMessages([
          {
            sender: "bot",
            text: "Hi! I can answer questions about our services, pricing, hours, and more. What would you like to know?",
            images: [],
          },
        ]);
      }
      return next;
    });
  }

  async function handleSubmit(e) {
    e.preventDefault();
    const message = input.trim();
    if (!message) return;

    setMessages((prev) => [...prev, { sender: "user", text: message, images: [] }]);
    setInput("");
    setIsTyping(true);

    try {
      const res = await fetch(`${backendUrl}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, history: historyRef.current }),
      });
      const data = await res.json();

      // FastAPI errors come back as { detail: "..." } with a non-2xx status.
      // Never let a bad response get added to the conversation history —
      // a broken history entry would make every future message fail too.
      if (!res.ok || typeof data.reply !== "string") {
        setMessages((prev) => [
          ...prev,
          { sender: "bot", text: "Sorry, something went wrong. Please try again.", images: [] },
        ]);
        return;
      }

      setMessages((prev) => [
        ...prev,
        { sender: "bot", text: data.reply, images: data.images || [] },
      ]);

      historyRef.current.push({ role: "user", content: message });
      historyRef.current.push({ role: "assistant", content: data.reply });
      if (historyRef.current.length > 10) {
        historyRef.current = historyRef.current.slice(-10);
      }
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          sender: "bot",
          text: "Sorry, I couldn't connect. Please check your connection and try again.",
          images: [],
        },
      ]);
    } finally {
      setIsTyping(false);
    }
  }

  return (
    <div className={styles.root}>
      <button className={styles.toggleBtn} aria-label="Open chat" onClick={toggleOpen}>
        {label}
      </button>

      <div className={`${styles.chatWindow} ${isOpen ? "" : styles.hidden}`}>
        <div className={styles.header}>
          <span>{label}</span>
          <button
            className={styles.closeBtn}
            aria-label="Close chat"
            onClick={() => setIsOpen(false)}
          >
            &times;
          </button>
        </div>

        <div className={styles.messages}>
          {messages.map((m, i) => (
            <div key={i}>
              <div className={`${styles.message} ${m.sender === "user" ? styles.user : styles.bot}`}>
                {m.text}
              </div>
              {m.images?.map((img, j) => (
                <img
                  key={j}
                  src={img.url}
                  alt={img.alt || ""}
                  className={styles.messageImage}
                />
              ))}
            </div>
          ))}
          {isTyping && (
            <div className={`${styles.message} ${styles.bot} ${styles.typing}`}>Typing...</div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form className={styles.inputForm} onSubmit={handleSubmit}>
          <input
            className={styles.input}
            type="text"
            placeholder="Ask a question..."
            autoComplete="off"
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />
          <button type="submit">Send</button>
        </form>
      </div>
    </div>
  );
}
