import os
import tempfile
import torch
import sounddevice as sd
import numpy as np
import whisper
from TTS.api import TTS
import wave

# -------- Speech-to-Text (Whisper) --------
_whisper_model = None
def load_stt():
    global _whisper_model
    if _whisper_model is None:
        _whisper_model = whisper.load_model("small")  # multilingual
    return _whisper_model

def transcribe_audio(file_path: str) -> str:
    model = load_stt()
    result = model.transcribe(file_path)
    return result["text"]

# -------- Text-to-Speech (Coqui TTS) --------
_tts_model = None
def load_tts():
    global _tts_model
    if _tts_model is None:
        _tts_model = TTS("tts_models/en/ljspeech/vits")
    return _tts_model

def speak_text(text: str, play: bool = True) -> str:
    model = load_tts()
    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
        output_path = f.name
    model.tts_to_file(text=text, file_path=output_path)
    
    if play:
        with wave.open(output_path, "rb") as wf:
            sr = wf.getframerate()
            data = wf.readframes(wf.getnframes())
            audio = np.frombuffer(data, dtype=np.int16)
            sd.play(audio, samplerate=sr)
            sd.wait()
    return output_path
