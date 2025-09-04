import os
from llama_cpp import Llama

# Path to your downloaded model (adjust if needed)
MODEL_PATH = "models/mistral-7b-instruct-v0.1.Q4_K_M.gguf"

# Initialize the LLM
llm = Llama(
    model_path=MODEL_PATH,
    n_threads=4,       # use 4 CPU threads (tune this depending on your Mac)
    n_ctx=2048,        # context size (how much conversation it remembers)
    verbose=False
)

# ---- Rule-based guardrails ----
def rule_based_reply(user_text: str) -> str:
    txt = user_text.lower()
    if "price" in txt or "cost" in txt:
        return "Our agent will share the pricing details with you shortly."
    if "hello" in txt or "hi" in txt:
        return "Hello! This is our automated assistant. How are you today?"
    if "not interested" in txt:
        return "Understood. Thank you for your time!"
    return None  # fall back to AI

# ---- AI fallback ----
def ai_reply(user_text: str) -> str:
    prompt = f"""You are a polite call assistant.
The user said: "{user_text}"
Reply in one short, natural sentence."""
    
    output = llm(
        prompt,
        max_tokens=100,
        stop=["</s>", "User:"]
    )
    return output["choices"][0]["text"].strip()

# ---- Main reply function ----
def generate_reply(user_text: str) -> str:
    # Step 1: Try rule-based
    rb = rule_based_reply(user_text)
    if rb:
        return rb
    # Step 2: Otherwise use AI
    return ai_reply(user_text)

# ---- Alias for Phase F ----
def hybrid_reply(user_text: str) -> str:
    return generate_reply(user_text)

# ---- Manual test ----
if __name__ == "__main__":
    while True:
        user = input("User: ")
        if user.lower() in ["quit", "exit"]:
            break
        reply = generate_reply(user)
        print("Bot:", reply)
