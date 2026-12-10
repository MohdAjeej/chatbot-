(function () {
  const scriptTag = document.currentScript;
  const BACKEND_URL = (scriptTag.getAttribute("data-backend-url") || "http://localhost:3001/api").replace(/\/+$/, "");
  const CLINIC_LABEL = scriptTag.getAttribute("data-label") || "Chat with us";
  const PRIVACY_POLICY_URL = scriptTag.getAttribute("data-privacy-policy-url") || `${window.location.origin}/privacy-policy`;
  const SESSION_STORAGE_KEY = "spreading-smiles-chat-session";

  let history = [];
  let sessionId = "";
  let onboardingStatus = null;
  let initializationComplete = false;
  let initializationPromise = null;

  const root = document.createElement("div");
  root.id = "dc-widget-root";
  root.innerHTML = `
    <button id="dc-toggle-btn" aria-label="Open chat"></button>
    <div id="dc-chat-window" class="dc-hidden">
      <div id="dc-chat-header">
        <span id="dc-chat-label"></span>
        <button id="dc-close-btn" aria-label="Close chat">&times;</button>
      </div>
      <div id="dc-messages" aria-live="polite"></div>
      <form id="dc-input-form" novalidate>
        <input id="dc-input" type="text" placeholder="Ask a question..." autocomplete="off" />
        <button type="submit">Send</button>
      </form>
    </div>
  `;
  document.body.appendChild(root);

  const toggleBtn = root.querySelector("#dc-toggle-btn");
  const chatWindow = root.querySelector("#dc-chat-window");
  const closeBtn = root.querySelector("#dc-close-btn");
  const messagesEl = root.querySelector("#dc-messages");
  const form = root.querySelector("#dc-input-form");
  const input = root.querySelector("#dc-input");
  const sendButton = form.querySelector("button[type='submit']");
  toggleBtn.textContent = CLINIC_LABEL;
  root.querySelector("#dc-chat-label").textContent = CLINIC_LABEL;

  function createSessionId() {
    const bytes = new Uint8Array(32);
    if (window.crypto && window.crypto.getRandomValues) {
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

  function setInputForState() {
    if (onboardingStatus === "ASK_MOBILE") {
      input.type = "tel";
      input.inputMode = "tel";
      input.autocomplete = "tel";
      input.placeholder = "Enter your mobile number...";
    } else if (onboardingStatus === "ASK_EMAIL") {
      input.type = "email";
      input.inputMode = "email";
      input.autocomplete = "email";
      input.placeholder = "Enter your email address...";
    } else if (onboardingStatus === "ASK_NAME") {
      input.type = "text";
      input.inputMode = "text";
      input.autocomplete = "name";
      input.placeholder = "Enter your name...";
    } else {
      input.type = "text";
      input.inputMode = "text";
      input.autocomplete = "off";
      input.placeholder = "Ask a question...";
    }
  }

  function addMessage(sender, text, images = [], options = {}) {
    const bubble = document.createElement("div");
    bubble.className = `dc-message dc-${sender}`;
    bubble.textContent = text;

    if (options.privacy) {
      bubble.appendChild(document.createTextNode(" "));
      const link = document.createElement("a");
      link.href = PRIVACY_POLICY_URL;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      link.textContent = "Privacy Policy";
      bubble.appendChild(link);
    }
    messagesEl.appendChild(bubble);

    images.forEach((image) => {
      const imageEl = document.createElement("img");
      imageEl.src = image.url;
      imageEl.alt = image.alt || "";
      imageEl.className = "dc-message-image";
      messagesEl.appendChild(imageEl);
    });
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function initializeSession() {
    if (initializationPromise) return initializationPromise;
    input.disabled = true;
    sendButton.disabled = true;

    initializationPromise = (async () => {
      try {
        try {
          sessionId = window.localStorage.getItem(SESSION_STORAGE_KEY) || "";
        } catch {
          sessionId = "";
        }

        let statusData = null;
        if (sessionId) {
          const statusResponse = await fetch(`${BACKEND_URL}/onboarding/status`, {
            headers: { "X-Chat-Session-ID": sessionId },
          });
          if (statusResponse.ok) {
            statusData = await readJsonResponse(statusResponse);
          } else if (statusResponse.status !== 404) {
            await readJsonResponse(statusResponse);
          }
        }

        if (!statusData) {
          if (!sessionId) sessionId = createSessionId();
          try {
            window.localStorage.setItem(SESSION_STORAGE_KEY, sessionId);
          } catch {
            // Keep using this in-memory session for the current page view.
          }
          const startResponse = await fetch(`${BACKEND_URL}/onboarding/start`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ session_id: sessionId }),
          });
          statusData = await readJsonResponse(startResponse);
        }

        onboardingStatus = statusData.onboarding_status;
        history = [];
        if (onboardingStatus === "ASK_NAME") {
          addMessage("bot", "We collect your name, mobile number, and email so our team can respond to your questions and follow up. Please review our privacy policy before continuing.", [], { privacy: true });
        }
        addMessage("bot", onboardingStatus === "COMPLETED" ? "Welcome back! How can I assist you today?" : statusData.prompt);
        initializationComplete = true;
        setInputForState();
        input.disabled = false;
        sendButton.disabled = false;
        input.focus();
      } catch {
        addMessage("bot", "I couldn't connect just now. Please close and reopen the chat to try again.");
        initializationPromise = null;
      }
    })();

    return initializationPromise;
  }

  toggleBtn.addEventListener("click", () => {
    chatWindow.classList.toggle("dc-hidden");
    if (!chatWindow.classList.contains("dc-hidden")) {
      if (!initializationComplete) initializeSession();
      else input.focus();
    }
  });
  closeBtn.addEventListener("click", () => chatWindow.classList.add("dc-hidden"));

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const message = input.value.trim();
    if (!message || !initializationComplete || sendButton.disabled) return;

    addMessage("user", message);
    input.value = "";
    input.disabled = true;
    sendButton.disabled = true;
    addTypingIndicator();

    try {
      if (onboardingStatus !== "COMPLETED") {
        const response = await fetch(`${BACKEND_URL}/onboarding/step`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ session_id: sessionId, value: message }),
        });
        const data = await readJsonResponse(response);
        onboardingStatus = data.onboarding_status;
        setInputForState();
        addMessage("bot", data.message);
      } else {
        const response = await fetch(`${BACKEND_URL}/chat`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message, history, session_id: sessionId }),
        });
        const data = await readJsonResponse(response);
        if (typeof data.reply !== "string") throw new Error("Invalid chat response.");
        addMessage("bot", data.reply, data.images || []);
        history.push({ role: "user", content: message });
        history.push({ role: "assistant", content: data.reply });
        if (history.length > 10) history = history.slice(-10);
      }
    } catch {
      addMessage("bot", "Sorry, I couldn't save that or connect. Please try again.");
      input.value = message;
    } finally {
      removeTypingIndicator();
      input.disabled = false;
      sendButton.disabled = false;
      input.focus();
    }
  });

  function addTypingIndicator() {
    const bubble = document.createElement("div");
    bubble.className = "dc-message dc-bot dc-typing";
    bubble.id = "dc-typing-indicator";
    bubble.textContent = "Typing...";
    messagesEl.appendChild(bubble);
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function removeTypingIndicator() {
    root.querySelector("#dc-typing-indicator")?.remove();
  }
})();
