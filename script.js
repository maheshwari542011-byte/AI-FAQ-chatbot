/**
 * AI-Powered FAQ Chatbot - Frontend Logic
 * Handles sending user messages to the Flask backend, rendering left/right
 * chat bubbles with timestamps, showing a typing indicator, and clearing chat.
 */

const chatMessages = document.getElementById("chatMessages");
const chatForm = document.getElementById("chatForm");
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const clearChatBtn = document.getElementById("clearChatBtn");
const exampleButtons = document.querySelectorAll(".example-chip");

// Use relative URL when served by Flask, or fallback to localhost if opened directly as file://
const API_BASE_URL =
  window.location.protocol === "file:" ? "http://127.0.0.1:5000" : "";

const WELCOME_TEXT =
  "Hi there! I'm your AI-Powered FAQ Assistant.\n" +
  "Ask me anything about Artificial Intelligence, Machine Learning, Python, Data Science, or Technology — or click an example question above to get started!";

let isWaitingForReply = false;

/**
 * Format current time as HH:MM AM/PM for message timestamps.
 */
function getCurrentTimestamp() {
  return new Date().toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });
}

/**
 * Create the SVG bot avatar element used on bot message bubbles.
 */
function createBotAvatar() {
  const avatar = document.createElement("div");
  avatar.className = "msg-avatar";
  avatar.setAttribute("aria-hidden", "true");
  avatar.innerHTML = `
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <rect x="3" y="8" width="18" height="12" rx="4"></rect>
      <path d="M12 2v4"></path>
      <circle cx="9" cy="14" r="1.2" fill="currentColor"></circle>
      <circle cx="15" cy="14" r="1.2" fill="currentColor"></circle>
      <path d="M9.5 17.2c.8.6 1.6.8 2.5.8s1.7-.2 2.5-.8"></path>
    </svg>
  `;
  return avatar;
}

/**
 * Scroll the chat container smoothly to the newest message.
 */
function scrollToBottom() {
  chatMessages.scrollTop = chatMessages.scrollHeight;
}

/**
 * Append a message bubble to the chat feed.
 * @param {"user" | "bot"} sender - Who sent the message.
 * @param {string} text - Message content.
 * @param {object} [meta] - Optional metadata (category, confidence, found).
 */
function appendMessage(sender, text, meta = {}) {
  const row = document.createElement("div");
  row.className = `message-row ${sender}`;

  if (sender === "bot") {
    row.appendChild(createBotAvatar());
  }

  const content = document.createElement("div");
  content.className = "message-content";

  const bubble = document.createElement("div");
  bubble.className = "message-bubble";
  bubble.textContent = text;
  content.appendChild(bubble);

  const metaRow = document.createElement("div");
  metaRow.className = "message-meta";

  const timeSpan = document.createElement("span");
  timeSpan.textContent = getCurrentTimestamp();
  metaRow.appendChild(timeSpan);

  // Show topic & similarity score badge when an FAQ match is found
  if (
    sender === "bot" &&
    meta.found &&
    meta.matched_question &&
    typeof meta.confidence === "number"
  ) {
    const badge = document.createElement("span");
    badge.className = "match-badge";
    const pct = Math.round(meta.confidence * 100);
    badge.textContent = `${meta.category || "FAQ"} • ${pct}% match`;
    metaRow.appendChild(badge);
  }

  content.appendChild(metaRow);
  row.appendChild(content);
  chatMessages.appendChild(row);
  scrollToBottom();
}

/**
 * Show an animated typing indicator while the backend processes the request.
 * @returns {HTMLElement} The typing indicator element so it can be removed later.
 */
function showTypingIndicator() {
  const row = document.createElement("div");
  row.className = "message-row bot";
  row.id = "typingIndicator";

  row.appendChild(createBotAvatar());

  const content = document.createElement("div");
  content.className = "message-content";

  const bubble = document.createElement("div");
  bubble.className = "message-bubble typing-bubble";
  bubble.setAttribute("aria-label", "Chatbot is typing");
  bubble.innerHTML = `
    <span class="typing-dot"></span>
    <span class="typing-dot"></span>
    <span class="typing-dot"></span>
  `;

  content.appendChild(bubble);
  row.appendChild(content);
  chatMessages.appendChild(row);
  scrollToBottom();
  return row;
}

/**
 * Send a question to the Flask backend and render the chatbot's reply.
 * @param {string} questionText
 */
async function sendQuestion(questionText) {
  const trimmed = questionText.trim();
  if (!trimmed || isWaitingForReply) {
    return;
  }

  isWaitingForReply = true;
  sendBtn.disabled = true;

  // Render user message on the right
  appendMessage("user", trimmed);
  userInput.value = "";

  // Show typing indicator on the left
  const typingNode = showTypingIndicator();

  try {
    const response = await fetch(`${API_BASE_URL}/api/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ message: trimmed }),
    });

    const data = await response.json();

    // Small natural pause so the typing indicator feels responsive yet readable
    await new Promise((resolve) => setTimeout(resolve, 350));
    typingNode.remove();

    if (!response.ok) {
      appendMessage(
        "bot",
        data.error || "Sorry, something went wrong. Please try again."
      );
    } else {
      appendMessage("bot", data.reply, {
        found: data.found,
        category: data.category,
        confidence: data.confidence,
        matched_question: data.matched_question,
      });
    }
  } catch (error) {
    typingNode.remove();
    appendMessage(
      "bot",
      "Unable to reach the Python server. Please make sure 'python app.py' is running."
    );
    console.error("Chat request failed:", error);
  } finally {
    isWaitingForReply = false;
    sendBtn.disabled = false;
    userInput.focus();
  }
}

/**
 * Clear all messages and restore the initial welcome message.
 */
function resetChat() {
  chatMessages.innerHTML = "";
  appendMessage("bot", WELCOME_TEXT);
  userInput.focus();
}

// Form submission handler
chatForm.addEventListener("submit", (event) => {
  event.preventDefault();
  sendQuestion(userInput.value);
});

// Clear Chat button handler
clearChatBtn.addEventListener("click", resetChat);

// Example question chips handler
exampleButtons.forEach((button) => {
  button.addEventListener("click", () => {
    const question = button.getAttribute("data-question") || button.textContent;
    sendQuestion(question);
  });
});

// Initialize chat with welcome message on page load
resetChat();
