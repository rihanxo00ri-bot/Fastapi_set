from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from manger import ConnectionManager

app = FastAPI()
manager = ConnectionManager()


@app.get("/health")
def health():
    return {"Health": "Good", "status": "200", "server": "Live"}


html = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Baby Step Chat</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }
        body {
            background: #0f172a;
            color: #f8fafc;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            padding: 16px;
        }
        .chat-card {
            width: 100%;
            max-width: 500px;
            height: 650px;
            background: #1e293b;
            border: 1px solid #334155;
            border-radius: 16px;
            display: flex;
            flex-direction: column;
            overflow: hidden;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.35);
        }
        .header {
            padding: 14px 18px;
            background: #0f172a;
            border-bottom: 1px solid #334155;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .header h1 { font-size: 1.05rem; font-weight: 600; }
        .status {
            font-size: 0.78rem;
            padding: 4px 10px;
            border-radius: 999px;
            background: #334155;
            color: #cbd5e1;
        }
        .status.online { background: #064e3b; color: #6ee7b7; }
        .online-bar {
            display: none;
            padding: 8px 16px;
            background: #162032;
            border-bottom: 1px solid #334155;
            gap: 6px;
            flex-wrap: wrap;
            align-items: center;
            font-size: 0.78rem;
            color: #94a3b8;
        }
        .user-pill {
            background: #0f172a;
            border: 1px solid #334155;
            color: #e2e8f0;
            padding: 2px 9px;
            border-radius: 999px;
            font-size: 0.75rem;
        }
        .user-pill.me { border-color: #3b82f6; color: #93c5fd; }
        #join-screen {
            padding: 28px 24px;
            display: flex;
            flex-direction: column;
            gap: 14px;
            margin: auto 0;
        }
        #join-screen p { color: #94a3b8; font-size: 0.9rem; }
        #chat-screen {
            display: none;
            flex-direction: column;
            flex: 1;
            min-height: 0;
        }
        #messages {
            flex: 1;
            overflow-y: auto;
            padding: 18px;
            display: flex;
            flex-direction: column;
            gap: 10px;
            list-style: none;
        }
        .msg {
            max-width: 78%;
            padding: 10px 14px;
            border-radius: 14px;
            font-size: 0.92rem;
            line-height: 1.4;
            word-wrap: break-word;
            white-space: pre-wrap;
        }
        .msg-meta {
            display: flex;
            justify-content: space-between;
            gap: 12px;
            font-size: 0.72rem;
            margin-bottom: 4px;
            opacity: 0.8;
        }
        .sender { font-weight: 600; }
        .msg.mine {
            align-self: flex-end;
            background: #2563eb;
            color: #ffffff;
            border-bottom-right-radius: 4px;
        }
        .msg.other {
            align-self: flex-start;
            background: #334155;
            color: #f1f5f9;
            border-bottom-left-radius: 4px;
        }
        .msg.system {
            align-self: center;
            background: transparent;
            color: #94a3b8;
            font-size: 0.8rem;
            padding: 4px 8px;
        }
        .input-bar {
            padding: 12px 14px;
            background: #0f172a;
            border-top: 1px solid #334155;
            display: flex;
            gap: 8px;
        }
        input {
            flex: 1;
            padding: 10px 14px;
            border-radius: 10px;
            border: 1px solid #475569;
            background: #1e293b;
            color: #f8fafc;
            font-size: 0.92rem;
            outline: none;
        }
        input:focus { border-color: #3b82f6; }
        button {
            padding: 10px 16px;
            border-radius: 10px;
            border: none;
            background: #2563eb;
            color: white;
            font-weight: 600;
            font-size: 0.9rem;
            cursor: pointer;
        }
        button:hover { background: #1d4ed8; }
        button:disabled { background: #475569; cursor: not-allowed; }
    </style>
</head>
<body>
    <div class="chat-card">
        <div class="header">
            <h1>Baby Step Chat</h1>
            <span id="status-badge" class="status">Disconnected</span>
        </div>

        <div id="online-bar" class="online-bar"></div>

        <div id="join-screen">
            <h2>Pick a username</h2>
            <p>Your name will appear on the messages you send in chat.</p>
            <input type="text" id="usernameInput" placeholder="e.g. Rihan" autocomplete="off" />
            <button id="joinBtn" onclick="joinChat()">Join Chat</button>
        </div>

        <div id="chat-screen">
            <ul id="messages"></ul>
            <div class="input-bar">
                <input type="text" id="messageText" placeholder="Type a message..." autocomplete="off" disabled />
                <button id="sendBtn" onclick="sendMessage()" disabled>Send</button>
            </div>
        </div>
    </div>

    <script>
        let ws = null;
        let currentUser = "";

        const joinScreen = document.getElementById("join-screen");
        const chatScreen = document.getElementById("chat-screen");
        const onlineBar = document.getElementById("online-bar");
        const usernameInput = document.getElementById("usernameInput");
        const messageInput = document.getElementById("messageText");
        const sendBtn = document.getElementById("sendBtn");
        const statusBadge = document.getElementById("status-badge");
        const messagesList = document.getElementById("messages");

        usernameInput.addEventListener("keydown", (e) => {
            if (e.key === "Enter") joinChat();
        });
        messageInput.addEventListener("keydown", (e) => {
            if (e.key === "Enter") sendMessage();
        });

        function joinChat() {
            const name = usernameInput.value.trim();
            if (!name) return;

            currentUser = name;
            const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
            const url = `${protocol}//${window.location.host}/ws/${encodeURIComponent(currentUser)}`;

            ws = new WebSocket(url);

            ws.onopen = () => {
                statusBadge.textContent = `Online as ${currentUser}`;
                statusBadge.classList.add("online");
                joinScreen.style.display = "none";
                onlineBar.style.display = "flex";
                chatScreen.style.display = "flex";
                messageInput.disabled = false;
                sendBtn.disabled = false;
                messageInput.focus();
            };

            ws.onmessage = (event) => {
                const payload = JSON.parse(event.data);
                if (payload.type === "chat") {
                    appendChatMessage(payload);
                } else if (payload.type === "system") {
                    appendSystemMessage(payload.text);
                } else if (payload.type === "users") {
                    renderOnlineUsers(payload.users);
                }
            };

            ws.onclose = () => {
                statusBadge.textContent = "Disconnected";
                statusBadge.classList.remove("online");
                messageInput.disabled = true;
                sendBtn.disabled = true;
                appendSystemMessage("Connection closed.");
            };
        }

        function sendMessage() {
            const text = messageInput.value.trim();
            if (!text || !ws || ws.readyState !== WebSocket.OPEN) return;
            ws.send(text);
            messageInput.value = "";
            messageInput.focus();
        }

        function renderOnlineUsers(users) {
            onlineBar.innerHTML = `<span>Online (${users.length}):</span>`;
            users.forEach((user) => {
                const pill = document.createElement("span");
                pill.className = `user-pill ${user === currentUser ? "me" : ""}`;
                pill.textContent = user === currentUser ? `${user} (You)` : user;
                onlineBar.appendChild(pill);
            });
        }

        function appendChatMessage({ sender, text, time }) {
            const isMine = sender === currentUser;
            const li = document.createElement("li");
            li.className = `msg ${isMine ? "mine" : "other"}`;

            const meta = document.createElement("div");
            meta.className = "msg-meta";

            const senderSpan = document.createElement("span");
            senderSpan.className = "sender";
            senderSpan.textContent = isMine ? "You" : sender;

            const timeSpan = document.createElement("span");
            timeSpan.textContent = time;

            meta.appendChild(senderSpan);
            meta.appendChild(timeSpan);

            const bodySpan = document.createElement("div");
            bodySpan.textContent = text;

            li.appendChild(meta);
            li.appendChild(bodySpan);
            messagesList.appendChild(li);
            messagesList.scrollTop = messagesList.scrollHeight;
        }

        function appendSystemMessage(text) {
            const li = document.createElement("li");
            li.className = "msg system";
            li.textContent = text;
            messagesList.appendChild(li);
            messagesList.scrollTop = messagesList.scrollHeight;
        }
    </script>
</body>
</html>
"""


@app.get("/")
async def get():
    return HTMLResponse(html)


@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(user_id, websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast_chat(user_id, data)
    except WebSocketDisconnect:
        manager.disconnect(user_id)
        await manager.broadcast_system(f"{user_id} left the chat")
        await manager.broadcast_users()