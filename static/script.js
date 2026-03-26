window.onload = function () {
  let chatbox = document.getElementById("chatbox");

  let botDiv = document.createElement("div");
  botDiv.className = "message bot";
  botDiv.innerText = "Hi 👋 Tell me your symptoms (fever, cold, headache...)";

  chatbox.appendChild(botDiv);
};

function sendMessage() {
  let input = document.getElementById("msg");
  let message = input.value;

  if (message === "") return;

  let chatbox = document.getElementById("chatbox");

  let userDiv = document.createElement("div");
  userDiv.className = "message user";
  userDiv.innerText = message;
  chatbox.appendChild(userDiv);

  let botDiv = document.createElement("div");
  botDiv.className = "message bot";
  botDiv.innerText = "Typing...";
  chatbox.appendChild(botDiv);

  fetch("http://127.0.0.1:5000/chat", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ message: message })
  })
  .then(res => res.json())
  .then(data => {
    botDiv.innerText = data.reply;
    chatbox.scrollTop = chatbox.scrollHeight;
  })
  .catch(() => {
    botDiv.innerText = "Server error 😓";
  });

  input.value = "";
}

document.getElementById("msg").addEventListener("keypress", function (e) {
  if (e.key === "Enter") sendMessage();
});