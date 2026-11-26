import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse

app = FastAPI()


async def fake_ai_stream(prompt: str):
    """
    Placeholder for a real LLM stream (e.g., Gemini / OpenAI async stream).
    Yields chunks one by one as they are generated.
    """
    reply = (
        f"Tumne poocha: '{prompt}'. "
        "AI projects mein WebSockets streaming aur live updates ke liye best hain."
    )
    for word in reply.split(" "):
        await asyncio.sleep(0.15)  # simulate token generation delay
        yield word + " "


@app.get("/")
async def home():
    # Simple test client page so you can try it right in the browser
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head><title>FastAPI AI WebSocket Demo</title></head>
    <body>
      <h2>AI Streaming over WebSocket</h2>
      <input id="prompt" type="text" placeholder="Apna prompt likho..." style="width:300px;" />
      <button onclick="sendPrompt()">Send</button>
      <pre id="output" style="background:#f4f4f4; padding:12px; margin-top:12px; white-space:pre-wrap;"></pre>

      <script>
        const ws = new WebSocket("ws://localhost:8000/ws/ai");
        const output = document.getElementById("output");

        ws.onmessage = (event) => {
          const data = JSON.parse(event.data);
          if (data.type === "chunk") {
            output.textContent += data.content;
          } else if (data.type === "done") {
            output.textContent += "\\n\\n[Complete]";
          }
        };

        function sendPrompt() {
          const input = document.getElementById("prompt");
          if (!input.value.trim()) return;
          output.textContent = "";
          ws.send(JSON.stringify({ prompt: input.value }));
          input.value = "";
        }
      </script>
    </body>
    </html>
    """)


@app.websocket("/ws/ai")
async def websocket_ai_endpoint(websocket: WebSocket):
    # 1. Connection accept karo
    await websocket.accept()

    try:
        while True:
            # 2. Client se prompt receive karo
            payload = await websocket.receive_json()
            prompt = payload.get("prompt", "").strip()
            if not prompt:
                continue

            # 3. Stream chunks wapas bhejo jaise-jaise ban rahe hain
            async for chunk in fake_ai_stream(prompt):
                await websocket.send_json({
                    "type": "chunk",
                    "content": chunk
                })

            # 4. Stream khatam hone ka signal bhejo
            await websocket.send_json({"type": "done"})

    except WebSocketDisconnect:
        print("Client disconnected")