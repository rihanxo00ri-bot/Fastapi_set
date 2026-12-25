import asyncio
import json
from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse

app = FastAPI()


# Method 1: Serve the frontend HTML directly from FastAPI
@app.get("/")
async def serve_frontend():
  return FileResponse("index.html")


async def order_events():
  events = [
      {"status": "Order received", "progress": 20},
      {"status": "Payment confirmed", "progress": 40},
      {"status": "Product packed", "progress": 60},
      {"status": "Order shipped", "progress": 80},
      {"status": "Order delivered", "progress": 100},
  ]

  for event in events:
    await asyncio.sleep(2)
    data = json.dumps(event)
    yield f"data: {data}\n\n"


@app.get("/track-order")
async def track_order():
  return StreamingResponse(
      order_events(),
      media_type="text/event-stream",
      headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
  )