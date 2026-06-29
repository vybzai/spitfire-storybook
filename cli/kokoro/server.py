"""
Kokoro TTS server — a tiny local HTTP wrapper around the Kokoro-82M model.

Runs entirely on your machine. Nothing is uploaded anywhere. The narrate CLI talks
to this over http://localhost:8081 by default (override with KOKORO_URL).

    pip install -r requirements.txt
    python server.py
    # health: curl http://localhost:8081/health

Model: hexgrad/Kokoro-82M v1.0 (full-precision PyTorch) — downloaded once from
Hugging Face on first run and cached locally.
"""
import io
import os
import numpy as np
import soundfile as sf
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from kokoro import KPipeline

app = FastAPI(title="Kokoro TTS Server")

LANG = os.environ.get("KOKORO_LANG", "a")  # 'a' = American English; see Kokoro docs for more
print(f"Loading Kokoro pipeline (lang='{LANG}', Kokoro-82M)...")
pipeline = KPipeline(lang_code=LANG, repo_id="hexgrad/Kokoro-82M")
print("Pipeline ready. Serving on port 8081.")

VOICES = ["af_heart", "af_bella", "af_nicole", "af_sarah", "af_sky",
          "am_adam", "am_michael", "bf_emma", "bf_isabella", "bm_george", "bm_lewis"]


class TTSRequest(BaseModel):
    text: str
    voice: str = "af_heart"


@app.get("/health")
def health():
    return {"status": "ok", "model": "Kokoro-82M", "version": "0.9.4", "voices": VOICES}


@app.post("/tts")
def generate_tts(req: TTSRequest):
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text is required")
    if len(req.text) > 50000:
        raise HTTPException(status_code=400, detail="Text too long (max 50k chars)")
    if req.voice not in VOICES:
        raise HTTPException(status_code=400, detail=f"Unknown voice. Available: {VOICES}")
    try:
        segments = list(pipeline(req.text, voice=req.voice))
        if not segments:
            raise HTTPException(status_code=500, detail="No audio generated")
        audio = np.concatenate([s[2] for s in segments])
        buf = io.BytesIO()
        sf.write(buf, audio, 24000, format="WAV")
        buf.seek(0)
        return StreamingResponse(
            buf,
            media_type="audio/wav",
            headers={"Content-Disposition": 'attachment; filename="tts-output.wav"'},
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("KOKORO_PORT", "8081")))
