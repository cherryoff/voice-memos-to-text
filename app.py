import os
import tempfile
import subprocess
import shutil
from typing import Optional

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
import whisper

app = FastAPI()

# Global model variable
model = None

def load_model():
    global model
    model_name = os.getenv("ASR_MODEL", "base")
    print(f"Loading Whisper model: {model_name}...")
    model = whisper.load_model(model_name)
    print("Model loaded successfully.")

@app.on_event("startup")
def startup_event():
    load_model()

def convert_audio(input_path: str, output_path: str):
    """
    Convert audio to 16kHz mono WAV using ffmpeg.
    This fixes issues with low bitrate or obscure codecs.
    """
    command = [
        "ffmpeg",
        "-y",
        "-i", input_path,
        "-ar", "16000",
        "-ac", "1",
        "-c:a", "pcm_s16le",
        output_path
    ]
    subprocess.run(command, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

@app.post("/asr")
async def asr(
    audio_file: UploadFile = File(...),
    task: str = Form("transcribe"),
    language: Optional[str] = Form(None),
    output: str = Form("json")
):
    if not model:
        return JSONResponse(content={"error": "Model not loaded"}, status_code=500)

    # Create temporary directory for processing
    with tempfile.TemporaryDirectory() as tmpdir:
        input_path = os.path.join(tmpdir, audio_file.filename)
        # Suffix must be .wav for the converted file
        converted_path = os.path.join(tmpdir, "converted.wav")

        # Save uploaded file
        with open(input_path, "wb") as f:
            shutil.copyfileobj(audio_file.file, f)

        try:
            # Force conversion using system ffmpeg
            convert_audio(input_path, converted_path)
            
            # Decide on options
            options = {}
            if task == "translate":
                options["task"] = "translate"
            if language:
                options["language"] = language

            # Transcribe
            result = model.transcribe(converted_path, **options)

            return result

        except Exception as e:
            return JSONResponse(content={"error": str(e)}, status_code=500)
