#!/usr/bin/env python3
"""
Phase F Simulator — LLaMA Hybrid
- Bot speaks (TTS via Coqui) → user audio (WAV or mic) → Whisper STT → LLaMA hybrid reply → Bot speaks.
- Includes silence/no-answer handling and transcript saving.
- Now also saves transcript into Google Sheets (notes column).
"""

from phase_h_logger import log_event
import os, wave, argparse, time
from datetime import datetime
import numpy as np

# Mic deps are only needed in mic mode
try:
    import sounddevice as sd
except Exception:
    sd = None

# Phase D + E (you already have these)
from phase_d_test import transcribe_audio, synthesize_speech
from phase_e_reply import hybrid_reply  # LLaMA-backed hybrid

# Phase B helper (Google Sheets)
from sheets_helper import update_lead_notes, take_next_lead

BOT_WAV = "bot.wav"
TRANSCRIPT_FILE = "transcript.txt"

def play_audio(path: str):
    if os.system("which afplay > /dev/null 2>&1") == 0:
        os.system(f"afplay '{path}'")
    else:
        print(f"(Open and play manually): {path}")

def record_audio(filename="user_input.wav", seconds=5, samplerate=16000):
    if sd is None:
        raise RuntimeError("sounddevice not available. Install it or use --mode wav.")
    print(f"🎤 Speak now ({seconds}s)...")
    rec = sd.rec(int(seconds * samplerate), samplerate=samplerate, channels=1, dtype="int16")
    sd.wait()
    with wave.open(filename, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)  # int16
        wf.setframerate(samplerate)
        wf.writeframes(rec.tobytes())
    return filename

def is_silent_wav(path, threshold=500):
    try:
        with wave.open(path, "rb") as wf:
            frames = wf.readframes(wf.getnframes())
        arr = np.frombuffer(frames, dtype=np.int16)
        if arr.size == 0:
            return True
        return np.max(np.abs(arr)) < threshold
    except Exception:
        return False

def run_simulation(mode="wav", user_wav="test.wav", seconds=5, max_no_answer=2, max_turns=None):
    transcript = []
    no_answer = 0
    bot_text = "Hello, this is AI Call Bot. How are you today?"
    turn = 0

    # --- get next lead (Phase C) ---
    lead = take_next_lead(agent="Sirjeel")  # You can later make agent dynamic
    if not lead:
        print("❌ No leads available.")
        return
    lead_id = lead["lead_id"]
    print(f"📞 Working on lead_id={lead_id}, name={lead['name']}")

    while True:
        turn += 1
        ts = datetime.utcnow().isoformat()
        print(f"\n[{ts}] 🤖 Bot: {bot_text}")
        synthesize_speech(bot_text, BOT_WAV)
        play_audio(BOT_WAV)
        transcript.append(f"{datetime.utcnow().isoformat()} | Bot: {bot_text}")

        if mode == "wav":
            user_audio = user_wav
            if not os.path.exists(user_audio):
                print(f"❌ File not found: {user_audio}")
                break
        elif mode == "mic":
            user_audio = record_audio(seconds=seconds)
        else:
            print("❌ Unknown mode. Use --mode wav or --mode mic")
            break

        if is_silent_wav(user_audio):
            no_answer += 1
            print("⚠️  Silence detected.")
            transcript.append(f"{datetime.utcnow().isoformat()} | User: <silent>")
            if no_answer > max_no_answer:
                end_msg = "I could not hear you, so I’ll end the call now. Goodbye!"
                print(f"🤖 Bot: {end_msg}")
                synthesize_speech(end_msg, BOT_WAV)
                play_audio(BOT_WAV)
                transcript.append(f"{datetime.utcnow().isoformat()} | Bot: {end_msg}")
                break
            bot_text = "Hello? Are you still there?"
            continue
        else:
            no_answer = 0

        user_text = (transcribe_audio(user_audio) or "").strip()
        print(f"🧑 User: {user_text}")
        transcript.append(f"{datetime.utcnow().isoformat()} | User: {user_text}")

        if any(k in user_text.lower() for k in ["bye", "goodbye", "no thanks", "stop"]):
            end_msg = "Okay, I’ll end the call now. Goodbye!"
            print(f"🤖 Bot: {end_msg}")
            synthesize_speech(end_msg, BOT_WAV)
            play_audio(BOT_WAV)
            transcript.append(f"{datetime.utcnow().isoformat()} | Bot: {end_msg}")
            break

        try:
            bot_text = hybrid_reply(user_text)
        except Exception as e:
            print(f"⚠️ hybrid_reply error: {e}")
            bot_text = "Sorry, I'm having trouble understanding. Could you say that again?"

        if max_turns is not None and turn >= max_turns:
            end_msg = "Ending simulation after max turns. Goodbye!"
            print(f"🤖 Bot: {end_msg}")
            synthesize_speech(end_msg, BOT_WAV)
            play_audio(BOT_WAV)
            transcript.append(f"{datetime.utcnow().isoformat()} | Bot: {end_msg}")
            break

    # --- save transcript to file ---
    transcript_str = "\n".join(transcript)
    with open(TRANSCRIPT_FILE, "w") as f:
        f.write(transcript_str)
    print(f"\n📄 Transcript saved: {TRANSCRIPT_FILE}")

    # --- save transcript to Google Sheets ---
    try:
        update_lead_notes(lead_id, transcript_str)
        print(f"✅ Transcript also saved to Google Sheets for lead_id={lead_id}")
    except Exception as e:
        print(f"⚠️ Could not update Google Sheets: {e}")

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["wav", "mic"], default="wav")
    p.add_argument("--user-wav", default="test.wav")
    p.add_argument("--seconds", type=int, default=5)
    p.add_argument("--max-no-answer", type=int, default=2)
    p.add_argument("--max-turns", type=int, default=1)
    args = p.parse_args()

    run_simulation(
        mode=args.mode,
        user_wav=args.user_wav,
        seconds=args.seconds,
        max_no_answer=args.max_no_answer,
        max_turns=args.max_turns
    )
