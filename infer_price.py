import os
import json
from typing import Any, Dict, List, Optional

try:
    import google.generativeai as genai
except Exception:
    genai = None


PROMPT = """
You are an assistant that extracts a renter's budget from a rental search conversation.

Input: a conversation as a JSON array of messages. Each message has fields like {"role": "user|assistant", "content": "..."}.

Extract the following field as a single JSON object:
{
  "price_pcm": integer|null                // Monthly budget. If a range is given, choose the upper bound. If weekly is given, convert: round(weekly * 52 / 12)
}

Rules:
- Base your answers only on the conversation content.
- If a budget is not clearly specified, set it to null.
- Prefer monthly prices; convert weekly to monthly when needed.
- If a range is given (e.g., "£4,000 to £4,500"), use the upper bound (e.g., 4500).

Return only minified JSON with that exact key. No code fences.
"""


def configure_model() -> Any:
    if genai is None:
        raise SystemExit("google-generativeai is not installed. Install it and rerun.")
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("GEMINI_API_KEY is not set. Export it or add to your .env.")
    genai.configure(api_key=api_key)
    model_name = os.getenv("GEMINI_MODEL", "models/gemini-2.5-flash")
    return genai.GenerativeModel(model_name)


def infer_from_conversation(model: Any, messages: List[Dict[str, Any]]) -> Dict[str, Any]:
    convo_json = json.dumps(messages, ensure_ascii=False)
    prompt = f"{PROMPT}\nCONVERSATION:\n{convo_json}"
    resp = model.generate_content(prompt)
    text = (resp.text or "").strip()

    if text.startswith("```"):
        text = text.strip("`\n ")
        if text.lower().startswith("json"):
            text = text[4:].strip()

    obj = {"price_pcm": None}
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict) and "price_pcm" in parsed:
            obj["price_pcm"] = parsed["price_pcm"]
    except Exception:
        pass
    return obj


def infer_price_from_messages(messages: List[str]) -> Optional[int]:
    """Return inferred monthly price as int, or None if not found."""
    model = configure_model()
    msg_objs = [{"role": "user", "content": m} for m in messages]
    result = infer_from_conversation(model, msg_objs)
    val = result.get("price_pcm")
    if isinstance(val, (int, float)):
        return int(val)
    return None
