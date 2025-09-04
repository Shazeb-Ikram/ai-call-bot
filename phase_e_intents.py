from __future__ import annotations
from typing import Tuple
import re

# Supported intents
INTENTS = [
    "GREETING",
    "NOT_INTERESTED",
    "CALL_LATER",
    "ASK_PRICE",
    "CONFIRM_YES",
    "GOODBYE",
    "UNKNOWN",
]

# Priority when multiple match
PRIORITY = [
    "NOT_INTERESTED",
    "CALL_LATER",
    "ASK_PRICE",
    "GREETING",
    "CONFIRM_YES",
    "GOODBYE",
]

# Keyword lists (English, Urdu incl. Roman Urdu, Arabic)
KW = {
    "GREETING": [
        "hello", "hi", "hey", "assalam", "salam", "asalamu", "asalam", "السلام عليكم", "مرحبا",
    ],
    "NOT_INTERESTED": [
        "not interested", "no interest", "stop calling", "don't call",
        "interested nahi", "dilchaspi nahi", "chahiye nahi", "zaroorat nahi", "rehne do", "mat karo",
        "نہیں چاہیئے", "دلچسپی نہیں", "غير مهتم", "مش مهتم", "لا اريد", "ما بدي",
    ],
    "CALL_LATER": [
        "call later", "later", "some other time", "tomorrow", "next week", "busy", "at work",
        "baad me", "baad mein", "phir", "kal", "fursat", "free nahi",
        "اتصل لاحقًا", "اتصل لاحقا", "بعدين", "لاحقاً", "مشغول", "بعد",
    ],
    "ASK_PRICE": [
        "price", "cost", "rate", "how much", "charges", "fees",
        "kitna", "qeemat", "kimat", "daam", "rate kya", "qeemat kya",
        "السعر", "التكلفة", "كم السعر", "كم", "ثمن",
    ],
    "CONFIRM_YES": [
        "yes", "yeah", "yep", "sure", "ok", "okay",
        "haan", "han", "ji", "theek", "ٹھیک ہے", "جی",
        "نعم", "أجل", "تمام",
    ],
    "GOODBYE": [
        "bye", "goodbye", "see you", "khuda hafiz", "allah hafiz", "fi amanillah", "مع السلامة",
    ],
}

# Try to detect language quickly.
# Uses langdetect if available; falls back to script heuristics.
def detect_language(text: str) -> str:
    t = text.strip()
    if not t:
        return "en"
    try:
        from langdetect import detect
        lang = detect(t)
        # Normalize: map similar codes to our set
        if lang in ("ur", "hi", "fa"):  # treat Hindi/Farsi-ish Roman Urdu as Urdu
            return "ur"
        if lang.startswith("ar"):
            return "ar"
        return "en"
    except Exception:
        # Heuristic: Arabic/Urdu script range
        if re.search(r"[\u0600-\u06FF]", t):
            # Could be Urdu or Arabic; default Arabic if common Arabic words
            if re.search(r"(السلام|مرحبا|السعر|نعم|أجل|اتصل)", t):
                return "ar"
            return "ur"
        return "en"

def normalize(text: str) -> str:
    t = text.lower()
    # simple punctuation collapse
    t = re.sub(r"[\s]+", " ", t)
    return t

def detect_intent(text: str) -> str:
    t = normalize(text)
    hits = set()
    for intent, words in KW.items():
        for w in words:
            if w in t:
                hits.add(intent)
                break
    if not hits:
        return "UNKNOWN"
    for intent in PRIORITY:
        if intent in hits:
            return intent
    return "UNKNOWN"

def analyze(text: str) -> Tuple[str, str]:
    """Return (intent, lang)"""
    lang = detect_language(text)
    intent = detect_intent(text)
    return intent, lang

if __name__ == "__main__":
    tests = [
        "Assalam o Alaikum, I’m busy right now, call later please.",
        "Price kia hoga?",
        "I'm not interested, thanks.",
        "مرحبا، كم السعر؟",
        "haan theek hai",
        "khuda hafiz",
    ]
    for s in tests:
        print(s, "=>", analyze(s))
