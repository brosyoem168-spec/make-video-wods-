import os
import edge_tts
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
API_KEY = os.getenv("API_KEY", "")

class Speech(BaseModel):
    input: str = Field(min_length=1, max_length=500)
    voice: str = "en-US-JennyNeural"
    speed: float = Field(1.0, ge=0.5, le=1.5)

@app.get("/")
def home():
    return {"status": "ok"}

@app.post("/v1/audio/speech")
async def speech(req: Speech, authorization: str = Header("")):
    if API_KEY and authorization != f"Bearer {API_KEY}":
        raise HTTPException(401, "Wrong key")
    rate = f"{round((req.speed - 1) * 100):+d}%"
    audio = bytearray()
    async for part in edge_tts.Communicate(req.input, req.voice, rate=rate).stream():
        if part["type"] == "audio":
            audio.extend(part["data"])
    return Response(bytes(audio), media_type="audio/mpeg")
