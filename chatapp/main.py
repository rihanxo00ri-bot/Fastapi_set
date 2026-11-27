from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from manger import ConnectionManager

app = FastAPI()
manager = ConnectionManager()


@app.get("/health")
def health():
    return {
        "Health": "Good",
        "status": "200",
        "server": "Live",
    }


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
            max-width: 480px;
            height: 620px;
            background: #1e293b;
            border: 1px solid #334155;
            border-radius: 16px;
            display: flex;
            flex-direction: column;
            overflow: hidden;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.35);
        }
        .header {
            padding: 16px 20px;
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
        }
        .msg .sender {
            display: block;
            font-size: 0.72rem;
            font-weight: 600;
            margin-bottom: 3px;
            opacity: 0.8;
        }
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

        <!-- Step A: Ask for username before opening the socket -->
        <div id="join-screen">
            <h2>Pick a username</h2>
            <p>Your name will appear on the messages you send in chat.</p>
            <input type="text" id="usernameInput" placeholder="e.g. Alex" autocomplete="off" />
            <button id="joinBtn" onclick="joinChat()">Join Chat</button>
        </div>

        <!-- Step B: Chat room -->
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
        const usernameInput = document.getElementById("usernameInput");
        const messageInput = document.getElementById("messageText");
        const sendBtn = document.getElementById("sendBtn");
        const statusBadge = document.getElementById("status-badge");
        const messagesList = document.getElementById("messages");

        // Allow pressing Enter to join or send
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
                chatScreen.style.display = "flex";
                messageInput.disabled = false;
                sendBtn.disabled = false;
                messageInput.focus();
            };

            ws.onmessage = (event) => {
                renderIncoming(event.data);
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

        function renderIncoming(rawText) {
            // Backend sends "{user_id}: {data}" or "{user_id} left the chat"
            const separatorIndex = rawText.indexOf(": ");
            if (separatorIndex !== -1) {
                const sender = rawText.slice(0, separatorIndex);
                const body = rawText.slice(separatorIndex + 2);
                const isMine = sender === currentUser;

                const li = document.createElement("li");
                li.className = `msg ${isMine ? "mine" : "other"}`;

                const senderSpan = document.createElement("span");
                senderSpan.className = "sender";
                senderSpan.textContent = isMine ? "You" : sender;

                const bodySpan = document.createElement("span");
                bodySpan.textContent = body;

                li.appendChild(senderSpan);
                li.appendChild(bodySpan);
                messagesList.appendChild(li);
            } else {
                appendSystemMessage(rawText);
            }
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
            await manager.broadcast(f"{user_id}: {data}")
    except WebSocketDisconnect:
        manager.disconnect(user_id)
        await manager.broadcast(f"{user_id} left the chat")