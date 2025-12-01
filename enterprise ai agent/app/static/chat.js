// chat.js — simple front-end that sends POST to /api/chat (or /chat if you prefer)
const chatEl = document.getElementById("chat");
const inputEl = document.getElementById("input");
const sendBtn = document.getElementById("send");

function appendMessage(text, cls) {
  const wrapper = document.createElement("div");
  wrapper.className = "row";
  const msg = document.createElement("div");
  msg.className = "msg " + cls;
  msg.innerText = text;
  wrapper.appendChild(msg);
  chatEl.appendChild(wrapper);
  chatEl.scrollTop = chatEl.scrollHeight;
}

async function sendMessage() {
  const text = inputEl.value.trim();
  if (!text) return;
  appendMessage(text, "user");
  inputEl.value = "";
  // show loading placeholder
  appendMessage("...", "bot");
  // choose endpoint: use /api/chat (if you created that) else /chat (POST)
  const endpoint = "/api/chat"; // change to "/chat" if your POST route is /chat
  try {
    const resp = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text })
    });
    // remove the last '...' bot placeholder
    const placeholders = chatEl.querySelectorAll(".msg.bot");
    if (placeholders.length) placeholders[placeholders.length - 1].remove();

    if (!resp.ok) {
      const txt = await resp.text();
      appendMessage("Error: " + resp.status + " — " + txt, "bot");
      return;
    }
    const data = await resp.json();
    // server returns { reply: "..." }
    appendMessage(data.reply ?? JSON.stringify(data), "bot");
  } catch (err) {
    appendMessage("Network error: " + err.message, "bot");
  }
}

sendBtn.addEventListener("click", sendMessage);
inputEl.addEventListener("keydown", (e) => {
  if (e.key === "Enter") sendMessage();
});
