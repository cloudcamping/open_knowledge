import json

import uvicorn
from fastapi import FastAPI, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles

from app.agent import VoiceAgent
from app.config import get_settings

app = FastAPI(title="AI Voice Agent")

# Shared agent for HTTP endpoint (single-user)
http_agent = VoiceAgent()

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def index():
    with open("static/index.html") as f:
        return f.read()


@app.post("/api/voice")
async def voice_endpoint(file: UploadFile):
    """Accept audio upload, return audio response."""
    audio_bytes = await file.read()
    content_type = file.content_type or "audio/webm"

    response_audio, audio_ct, user_text, assistant_text = await http_agent.process(
        audio_bytes, content_type
    )

    return Response(
        content=response_audio,
        media_type=audio_ct,
        headers={
            "X-User-Text": user_text,
            "X-Assistant-Text": assistant_text,
        },
    )


@app.post("/api/reset")
async def reset_endpoint():
    """Reset conversation history."""
    http_agent.reset()
    return {"status": "ok"}


@app.websocket("/ws/voice")
async def websocket_voice(ws: WebSocket):
    """WebSocket endpoint for real-time voice interaction."""
    await ws.accept()
    agent = VoiceAgent()

    try:
        while True:
            message = await ws.receive()

            if "bytes" in message and message["bytes"]:
                # Binary audio data
                audio_bytes = message["bytes"]
                response_audio, audio_ct, user_text, assistant_text = (
                    await agent.process(audio_bytes)
                )

                # Send transcript as text first
                await ws.send_text(
                    json.dumps(
                        {
                            "type": "transcript",
                            "user": user_text,
                            "assistant": assistant_text,
                        }
                    )
                )
                # Then send audio response as binary
                await ws.send_bytes(response_audio)

            elif "text" in message and message["text"]:
                data = json.loads(message["text"])

                if data.get("type") == "reset":
                    agent.reset()
                    await ws.send_text(json.dumps({"type": "reset", "status": "ok"}))
                elif data.get("type") == "text":
                    # Text-only input (no STT needed)
                    response_audio, audio_ct, assistant_text = (
                        await agent.process_text(data["content"])
                    )
                    await ws.send_text(
                        json.dumps(
                            {
                                "type": "transcript",
                                "user": data["content"],
                                "assistant": assistant_text,
                            }
                        )
                    )
                    await ws.send_bytes(response_audio)

    except WebSocketDisconnect:
        pass


if __name__ == "__main__":
    settings = get_settings()
    uvicorn.run("app.main:app", host=settings.host, port=settings.port, reload=True)
