const chat = document.getElementById("chat");
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const screenBtn = document.getElementById("screen-btn");

function appendMessage(sender, message, isMarkdown = false) {
  const div = document.createElement("div");
  const content = isMarkdown ? marked.parse(message) : message;
  div.innerHTML = `<b>${sender}:</b> ${content}`;
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
}

sendBtn.onclick = async () => {
  const text = userInput.value.trim();
  if (!text) return;
  appendMessage("You", text);
  userInput.value = "";

  try {
    const res = await fetch("http://localhost:5005/followup", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ user_input: text }),
    });
    const data = await res.json();
    appendMessage("Assistant", data.reply, true); // Markdown enabled
  } catch (err) {
    appendMessage("Assistant", "Something went wrong. Please try again.");
  }
};

screenBtn.onclick = async () => {
  appendMessage("Assistant", "Grabbing your screen now...");
  try {
    const res = await fetch("http://localhost:5005/summarize", {
      method: "POST",
    });
    const data = await res.json();
    appendMessage("Assistant", data.summary, true); // Markdown enabled
  } catch (err) {
    appendMessage("Assistant", "Screen summary failed. Please try again.");
  }
};

userInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter") sendBtn.onclick();
});
