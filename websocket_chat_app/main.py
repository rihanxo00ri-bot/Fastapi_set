from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

app = FastAPI()


class ConnectionManager:
    """Sab active WebSocket connections ko manage karta hai."""

    def __init__(self) -> None:
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict) -> None:
        # Sab connected clients ko message bhejna
        disconnected: list[WebSocket] = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)

        for conn in disconnected:
            self.disconnect(conn)


manager = ConnectionManager()


@app.get("/")
async def get_chat_ui():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head>
      <title>FastAPI WebSocket Chat</title>
      <style>
        body { font-family: Arial, sans-serif; max-width: 650px; margin: 30px auto; }
        #messages { border: 1px solid #ccc; height: 320px; overflow-y: auto; padding: 10px; margin-bottom: 10px; }
        .msg { margin: 6px 0; }
        .system { color: #666; font-style: italic; }
      </style>
    </head>
    <body>
      <h2>Simple WebSocket Chat</h2>
      <div>
        <input id="username" type="text" placeholder="Tumhara naam (e.g. Rahul)" />
        <button id="connectBtn" onclick="connectChat()">Join Chat</button>
      </div>
      <br />
      <div id="messages"></div>
      <div>
        <input id="msgInput" type="text" placeholder="Message likho..." style="width: 75%;" disabled />
        <button id="sendBtn" onclick="sendMessage()" disabled>Send</button>
      </div>

      <script>
        let ws = null;

        function addLine(text, isSystem = false) {
          const box = document.getElementById("messages");
          const div = document.createElement("div");
          div.className = isSystem ? "msg system" : "msg";
          div.textContent = text;
          box.appendChild(div);
          box.scrollTop = box.scrollHeight;
        }

        function connectChat() {
          const nameInput = document.getElementById("username");
          const username = nameInput.value.trim() || "Anonymous";
          if (ws && ws.readyState === WebSocket.OPEN) return;

          ws = new WebSocket(`ws://localhost:8000/ws/chat/${encodeURIComponent(username)}`);

          ws.onopen = () => {
            nameInput.disabled = true;
            document.getElementById("connectBtn").disabled = true;
            document.getElementById("msgInput").disabled = false;
            document.getElementById("sendBtn").disabled = false;
          };

          ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            if (data.type === "system") {
              addLine(`*** ${data.content} ***`, true);
            } else if (data.type === "chat") {
              addLine(`${data.sender}: ${data.content}`);
            }
          };

          ws.onclose = () => {
            addLine("Connection closed.", true);
            document.getElementById("msgInput").disabled = true;
            document.getElementById("sendBtn").disabled = true;
          };
        }

        function sendMessage() {
          const input = document.getElementById("msgInput");
          const text = input.value.trim();
          if (!text || !ws || ws.readyState !== WebSocket.OPEN) return;

          ws.send(JSON.stringify({ content: text }));
          input.value = "";
        }

        document.getElementById("msgInput").addEventListener("keydown", (e) => {
          if (e.key === "Enter") sendMessage();
        });
      </script>
    </body>
    </html>
    """)


@app.websocket("/ws/chat/{username}")
async def chat_endpoint(websocket: WebSocket, username: str):
    await manager.connect(websocket)
    await manager.broadcast({"type": "system", "content": f"{username} ne chat join kiya"})

    try:
        while True:
            data = await websocket.receive_json()
            text = str(data.get("content", "")).strip()
            if not text:
                continue

            await manager.broadcast({
                "type": "chat",
                "sender": username,
                "content": text,
            })

    except WebSocketDisconnect:
        manager.disconnect(websocket)
        await manager.broadcast({"type": "system", "content": f"{username} chat se chala gaya"})