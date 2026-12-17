from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from speech import generate_speech

app = FastAPI()


@app.get("/")
def homepage():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.post("/generate")
def generate(text: str):
    audio_path = generate_speech(text)
    return FileResponse(audio_path, media_type="audio/wav")
