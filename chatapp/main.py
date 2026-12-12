from pathlib import Path

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from manger import ConnectionManager
from webrtc_signaling import handle_webrtc_signal

BASE_DIR = Path(__file__).resolve().parent
MAX_MESSAGE_LENGTH = 2000

app = FastAPI()
manager = ConnectionManager()
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")


@app.get("/health")
def health():
    return {
        "Health": "Good",
        "status": "200",
        "server": "Live",
    }


@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    user_id = user_id.strip()
    if not user_id or len(user_id) > 32:
        await websocket.close(code=1008, reason="Name must be 1-32 characters.")
        return

    await manager.connect(user_id, websocket)
    try:
        while True:
            payload = await websocket.receive_json()
            if not isinstance(payload, dict):
                continue

            if await handle_webrtc_signal(user_id, payload, manager):
                continue

            if payload.get("type") == "chat":
                text = payload.get("text")
                if not isinstance(text, str):
                    continue
                text = text.strip()
                if not text:
                    continue
                if len(text) > MAX_MESSAGE_LENGTH:
                    await websocket.send_json({
                        "type": "error",
                        "message": f"Messages must be {MAX_MESSAGE_LENGTH} characters or fewer.",
                    })
                    continue
                await manager.broadcast_chat(user_id, text)
    except WebSocketDisconnect:
        manager.disconnect(user_id)
        await manager.broadcast_system(f"{user_id} left the chat")
        await manager.broadcast_users()
