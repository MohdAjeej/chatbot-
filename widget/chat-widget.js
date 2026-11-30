(function () {
  // ---- Configuration ----
  // Set this on the <script> tag via data-backend-url, e.g.:
  // <script src="chat-widget.js" data-backend-url="https://your-backend.com/api"></script>
  const scriptTag = document.currentScript;
  const BACKEND_URL = scriptTag.getAttribute("data-backend-url") || "http://localhost:3001/api";
  const CLINIC_LABEL = scriptTag.getAttribute("data-label") || "Chat with us";
  
  // Auto-detect context based on current page URL
  function detectContext() {
    const url = window.location.href.toLowerCase();
    
    // If URL contains "spreading" or "dental" or "clinic" → dental context
    if (url.includes('spreading') || url.includes('dental') || url.includes('clinic') || url.includes('smile')) {
      return 'dental';
    }
    
    // If URL is ihp.ind.in (but not spreading_smiles path) → wellness context  
    if (url.includes('ihp.ind.in') && !url.includes('spreading')) {
      return 'wellness';
    }
    
    // Default to "both" for other URLs
    return 'both';
  }
  
  const CONTEXT = detectContext();

  let history = [];

  // ---- Build widget DOM ----
  const root = document.createElement("div");
  root.id = "dc-widget-root";
  root.innerHTML = `
    <button id="dc-toggle-btn" aria-label="Open chat">${CLINIC_LABEL}</button>
    <div id="dc-chat-window" class="dc-hidden">
      <div id="dc-chat-header">
        <span>${CLINIC_LABEL}</span>
        <button id="dc-close-btn" aria-label="Close chat">&times;</button>
      </div>
      <div id="dc-messages"></div>
      <form id="dc-input-form">
        <input id="dc-input" type="text" placeholder="Ask a question..." autocomplete="off" />
        <button type="submit">Send</button>
      </form>
    </div>
  `;
  document.body.appendChild(root);

  const toggleBtn = document.getElementById("dc-toggle-btn");
  const chatWindow = document.getElementById("dc-chat-window");
  const closeBtn = document.getElementById("dc-close-btn");
  const messagesEl = document.getElementById("dc-messages");
  const form = document.getElementById("dc-input-form");
  const input = document.getElementById("dc-input");

  toggleBtn.addEventListener("click", () => {
    chatWindow.classList.toggle("dc-hidden");
    if (!chatWindow.classList.contains("dc-hidden") && messagesEl.children.length === 0) {
      addMessage(
        "bot",
        "Hi! I can answer questions about our services, pricing, hours, and more. What would you like to know?"
      );
    }
  });
  closeBtn.addEventListener("click", () => chatWindow.classList.add("dc-hidden"));

  function addMessage(sender, text, images = []) {
    const bubble = document.createElement("div");
    bubble.className = `dc-message dc-${sender}`;
    bubble.textContent = text;
    messagesEl.appendChild(bubble);

    images.forEach((img) => {
      const imageEl = document.createElement("img");
      imageEl.src = img.url;
      imageEl.alt = img.alt || "";
      imageEl.className = "dc-message-image";
      messagesEl.appendChild(imageEl);
    });

    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function addTypingIndicator() {
    const bubble = document.createElement("div");
    bubble.className = "dc-message dc-bot dc-typing";
    bubble.id = "dc-typing-indicator";
    bubble.textContent = "Typing...";
    messagesEl.appendChild(bubble);
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function removeTypingIndicator() {
    const el = document.getElementById("dc-typing-indicator");
    if (el) el.remove();
  }

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const message = input.value.trim();
    if (!message) return;

    addMessage("user", message);
    input.value = "";
    addTypingIndicator();

    try {
      const res = await fetch(`${BACKEND_URL}/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, history, context: CONTEXT }),
      });
      const data = await res.json();
      removeTypingIndicator();

      // FastAPI errors come back as { detail: "..." } with a non-2xx status.
      // Treat any non-ok response (or a missing reply) as a failure, and
      // never let a bad response get added to the conversation history —
      // a broken history entry would make every future message fail too.
      if (!res.ok || typeof data.reply !== "string") {
        addMessage("bot", "Sorry, something went wrong. Please try again.");
        return;
      }

      addMessage("bot", data.reply, data.images || []);
      history.push({ role: "user", content: message });
      history.push({ role: "assistant", content: data.reply });

      // Keep history from growing unbounded
      if (history.length > 10) history = history.slice(-10);
    } catch (err) {
      removeTypingIndicator();
      addMessage("bot", "Sorry, I couldn't connect. Please check your connection and try again.");
    }
  });
})();
