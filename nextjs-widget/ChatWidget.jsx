"use client";

import { useEffect, useRef, useState } from "react";
import styles from "./ChatWidget.module.css";

const SESSION_STORAGE_KEY = "spreading-smiles-chat-session";

function createSessionId() {
  const bytes = new Uint8Array(32);
  if (typeof window !== "undefined" && window.crypto?.getRandomValues) {
    window.crypto.getRandomValues(bytes);
    return Array.from(bytes, (value) => value.toString(16).padStart(2, "0")).join("");
  }
  throw new Error("Secure session identifiers are not supported by this browser.");
}

async function readJsonResponse(response) {
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(data.detail || "The request could not be completed.");
    error.status = response.status;
    throw error;
  }
  return data;
}

/**
 * Conversational lead collection followed by the existing AI chat flow.
 * The browser stores only a random session identifier; contact details stay
 * in the backend database and never enter this component's AI history.
 */
export default function ChatWidget({
  backendUrl = process.env.NEXT_PUBLIC_CHATBOT_BACKEND_URL || "http://localhost:3001/api",
  privacyPolicyUrl = process.env.NEXT_PUBLIC_PRIVACY_POLICY_URL || "/privacy-policy",
  label = "Chat with us",
}) {
  const apiUrl = backendUrl.replace(/\/+$/, "");
  const [isOpen, setIsOpen] = useState(false);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const [onboardingStatus, setOnboardingStatus] = useState(null);
  const [isInitializing, setIsInitializing] = useState(false);
  const [sessionId, setSessionId] = useState("");
  const historyRef = useRef([]);
  const messagesEndRef = useRef(null);
  const initializationRef = useRef(false);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isTyping]);

  async function initializeSession() {
    if (isInitializing) return;
    setIsInitializing(true);
    try {
      let storedSessionId = "";
      try {
        storedSessionId = window.localStorage.getItem(SESSION_STORAGE_KEY) || "";
      } catch {
        // Continue with an in-memory session when browser storage is unavailable.
      }

      let statusData;
      if (storedSessionId) {
        const statusResponse = await fetch(
          `${apiUrl}/onboarding/status`,
          { headers: { "X-Chat-Session-ID": storedSessionId } }
        );
        if (statusResponse.ok) {
          statusData = await readJsonResponse(statusResponse);
        }
      }

      if (!statusData) {
        if (!storedSessionId) storedSessionId = createSessionId();
        try {
          window.localStorage.setItem(SESSION_STORAGE_KEY, storedSessionId);
        } catch {
          // The session remains usable for this page view.
        }
        const startResponse = await fetch(`${apiUrl}/onboarding/start`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ session_id: storedSessionId }),
        });
        statusData = await readJsonResponse(startResponse);
      }

      setSessionId(storedSessionId || statusData.session_id);
      setOnboardingStatus(statusData.onboarding_status);
      historyRef.current = [];

      if (statusData.onboarding_status === "ASK_NAME") {
        setMessages([
          { sender: "bot", type: "privacy", text: "We collect your name, mobile number, and email so our team can respond to your questions and follow up. Please review our privacy policy before continuing." },
          { sender: "bot", text: statusData.prompt },
        ]);
      } else if (statusData.onboarding_status === "COMPLETED") {
        setMessages([{ sender: "bot", text: "Welcome back! How can I assist you today?" }]);
      } else {
        setMessages([{ sender: "bot", text: statusData.prompt }]);
      }
    } catch {
      initializationRef.current = false;
      setMessages((current) => [
        ...current,
        { sender: "bot", text: "I couldn't connect just now. Please close and reopen the chat to try again." },
      ]);
    } finally {
      setIsInitializing(false);
    }
  }

  useEffect(() => {
    if (!isOpen || initializationRef.current) return;
    initializationRef.current = true;
    initializeSession();
  }, [isOpen]);

  function toggleOpen() {
    setIsOpen((open) => !open);
  }

  async function handleSubmit(event) {
    event.preventDefault();
    const message = input.trim();
    if (!message || !onboardingStatus || isTyping || isInitializing) return;

    setMessages((previous) => [...previous, { sender: "user", text: message, images: [] }]);
    setInput("");
    setIsTyping(true);

    try {
      if (onboardingStatus !== "COMPLETED") {
        const response = await fetch(`${apiUrl}/onboarding/step`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ session_id: sessionId, value: message }),
        });
        const data = await readJsonResponse(response);
        setOnboardingStatus(data.onboarding_status);
        setMessages((previous) => [...previous, { sender: "bot", text: data.message }]);
        return;
      }

      const response = await fetch(`${apiUrl}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, history: historyRef.current, session_id: sessionId }),
      });
      const data = await readJsonResponse(response);
      if (typeof data.reply !== "string") throw new Error("Invalid chat response.");

      setMessages((previous) => [
        ...previous,
        { sender: "bot", text: data.reply, images: data.images || [] },
      ]);
      historyRef.current.push({ role: "user", content: message });
      historyRef.current.push({ role: "assistant", content: data.reply });
      if (historyRef.current.length > 10) historyRef.current = historyRef.current.slice(-10);
    } catch {
      setMessages((previous) => [
        ...previous,
        { sender: "bot", text: "Sorry, I couldn't save that or connect. Please try again." },
      ]);
      setInput(message);
    } finally {
      setIsTyping(false);
    }
  }

  const inputType = onboardingStatus === "ASK_MOBILE" ? "tel" : onboardingStatus === "ASK_EMAIL" ? "email" : "text";
  const inputMode = onboardingStatus === "ASK_MOBILE" ? "tel" : onboardingStatus === "ASK_EMAIL" ? "email" : "text";
  const inputPlaceholder = onboardingStatus === "ASK_MOBILE"
    ? "Enter your mobile number..."
    : onboardingStatus === "ASK_EMAIL"
      ? "Enter your email address..."
      : "Ask a question...";

  return (
    <div className={styles.root}>
      <button className={styles.toggleBtn} aria-label="Open chat" onClick={toggleOpen}>
        {label}
      </button>

      <div className={`${styles.chatWindow} ${isOpen ? "" : styles.hidden}`} aria-live="polite">
        <div className={styles.header}>
          <span>{label}</span>
          <button className={styles.closeBtn} aria-label="Close chat" onClick={() => setIsOpen(false)}>
            &times;
          </button>
        </div>

        <div className={styles.messages}>
          {messages.map((message, index) => (
            <div key={index}>
              <div className={`${styles.message} ${message.sender === "user" ? styles.user : styles.bot}`}>
                {message.type === "privacy" ? (
                  <>
                    {message.text} {" "}
                    <a href={privacyPolicyUrl} target="_blank" rel="noopener noreferrer">Privacy Policy</a>
                  </>
                ) : message.text}
              </div>
              {message.images?.map((image, imageIndex) => (
                <img
                  key={imageIndex}
                  src={image.url}
                  alt={image.alt || ""}
                  className={styles.messageImage}
                />
              ))}
            </div>
          ))}
          {(isTyping || isInitializing) && (
            <div className={`${styles.message} ${styles.bot} ${styles.typing}`}>Typing...</div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form className={styles.inputForm} noValidate onSubmit={handleSubmit}>
          <input
            className={styles.input}
            type={inputType}
            inputMode={inputMode}
            autoComplete={onboardingStatus === "ASK_NAME" ? "name" : onboardingStatus === "ASK_MOBILE" ? "tel" : onboardingStatus === "ASK_EMAIL" ? "email" : "off"}
            placeholder={inputPlaceholder}
            value={input}
            disabled={!onboardingStatus || isTyping || isInitializing}
            onChange={(event) => setInput(event.target.value)}
          />
          <button type="submit" disabled={!onboardingStatus || isTyping || isInitializing}>Send</button>
        </form>
      </div>
    </div>
  );
}
