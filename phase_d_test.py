from TTS.api import TTS
import whisper

# --- TTS (text → speech) ---
_tts = TTS("tts_models/en/ljspeech/vits")

def synthesize_speech(text: str, out_path="bot_output.wav"):
    """
    Synthesize speech from text and save to WAV file.
    Returns the path to the generated file.
    """
    _tts.tts_to_file(text=text, file_path=out_path)
    return out_path

# --- STT (speech → text) ---
def transcribe_audio(path: str) -> str:
    """
    Transcribe audio from a WAV file into text.
    """
    model = whisper.load_model("small")
    result = model.transcribe(path)
    return result["text"]

# --- Quick test when run directly ---
if __name__ == "__main__":
    print("🔊 Testing TTS...")
    synthesize_speech("Hello, this is the AI Call Bot speaking.")
    print("TTS test complete. Saved to bot_output.wav")

    print("🎙️ Testing STT...")
    try:
        text = transcribe_audio("test.wav")
        print("You said:", text)
    except Exception as e:
        print("STT test failed:", e)
