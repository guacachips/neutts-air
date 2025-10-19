import os
import sys
import torch
import soundfile as sf
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from contextlib import asynccontextmanager

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))
from neuttsair.neutts import NeuTTSAir

app_state = {"tts": None, "models_loaded": False}


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Loading NeuTTS models...")
    app_state["tts"] = NeuTTSAir(
        backbone_repo="neuphonic/neutts-air",
        backbone_device="cpu",
        codec_repo="neuphonic/neucodec",
        codec_device="cpu"
    )
    app_state["models_loaded"] = True
    print("✓ Models loaded and ready!")
    yield
    print("Shutting down server...")


app = FastAPI(lifespan=lifespan)


class GenerateRequest(BaseModel):
    text: str
    ref_codes_path: str
    ref_text_path: str
    output_path: str


@app.get("/health")
def health_check():
    if not app_state["models_loaded"]:
        raise HTTPException(status_code=503, detail="Models still loading")
    return {"status": "ready"}


@app.post("/generate")
def generate_audio(req: GenerateRequest):
    if not app_state["models_loaded"]:
        raise HTTPException(status_code=503, detail="Models not loaded")
    
    if not os.path.exists(req.ref_codes_path):
        raise HTTPException(status_code=404, detail=f"Reference codes not found: {req.ref_codes_path}")
    
    if not os.path.exists(req.ref_text_path):
        raise HTTPException(status_code=404, detail=f"Reference text not found: {req.ref_text_path}")
    
    try:
        ref_codes = torch.load(req.ref_codes_path)
        
        with open(req.ref_text_path, "r") as f:
            ref_text = f.read().strip()
        
        wav = app_state["tts"].infer(req.text, ref_codes, ref_text)
        
        os.makedirs(os.path.dirname(req.output_path), exist_ok=True)
        sf.write(req.output_path, wav, 24000)
        
        duration = len(wav) / 24000
        return {
            "success": True,
            "message": f"Audio saved to {req.output_path}",
            "duration": round(duration, 2)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
