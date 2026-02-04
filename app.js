const API_BASE = "http://localhost:8000";

const chatWindow = document.getElementById("chat-window");
const chatForm = document.getElementById("chat-form");
const chatInput = document.getElementById("chat-input");
const sendBtn = document.getElementById("send-btn");
const statusPill = document.getElementById("status-pill");

/** @type {{role: "user" | "assistant", content: string}[]} */
const history = [];

function appendMessage(role, content) {
  const row = document.createElement("div");
  row.className = `message-row ${role}`;

  const avatar = document.createElement("div");
  avatar.className = `avatar ${role}`;
  avatar.textContent = role === "user" ? "You" : "J";

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = content;

  row.appendChild(avatar);
  row.appendChild(bubble);
  chatWindow.appendChild(row);
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

async function checkHealth() {
  try {
    const res = await fetch(`${API_BASE}/health`);
    if (!res.ok) throw new Error();
    statusPill.textContent = "Backend: online";
    statusPill.style.backgroundColor = "rgba(22, 163, 74, 0.25)";
  } catch {
    statusPill.textContent = "Backend: offline";
    statusPill.style.backgroundColor = "rgba(185, 28, 28, 0.3)";
  }
}

chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = chatInput.value.trim();
  if (!text) return;

  chatInput.value = "";
  appendMessage("user", text);
  history.push({ role: "user", content: text });

  sendBtn.disabled = true;
  sendBtn.textContent = "Thinking…";

  try {
    const res = await fetch(`${API_BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, history }),
    });

    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }

    const data = await res.json();
    const reply = data.reply || "(No reply from assistant)";
    appendMessage("assistant", reply);
    history.push({ role: "assistant", content: reply });
  } catch (err) {
    appendMessage(
      "assistant",
      "I ran into a problem talking to the backend. Check that it is running on port 8000."
    );
    console.error(err);
  } finally {
    sendBtn.disabled = false;
    sendBtn.textContent = "Send";
    chatInput.focus();
  }
});

checkHealth();

