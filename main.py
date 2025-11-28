import os
import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from infer_price import infer_price_from_messages
from price_match_simple import load_prices, closest_prices
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

app = FastAPI()

DATA_PATH = os.getenv("RIGHTMOVE_OUTPUT", "data/dataset_rightmove-scraper_2025-10-18_08-53-11-238.json")  # cleaned (may not have url)
PRICES_PATH = os.getenv("PRICES_JSON", "data/prices.json")
RAW_PATH = os.getenv("RIGHTMOVE_INPUT", "data/properties/dataset_rightmove-scraper_2025-10-18_08-53-11-238.json")  # original with urls

class MatchmakeRequest(BaseModel):
    conversation: list[str]  # simple list of message contents for MVP
    limit: int | None = 3

def load_properties():
    try:
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []

def build_url_index():
    """Load original Rightmove dataset and build id->url map."""
    index = {}
    try:
        with open(RAW_PATH, "r", encoding="utf-8") as f:
            raw = json.load(f)
        items = []
        if isinstance(raw, dict) and "properties" in raw:
            items = raw["properties"]
        elif isinstance(raw, list):
            items = raw
        for p in items:
            pid = str(p.get("id", ""))
            if pid:
                index[pid] = p.get("url")
    except Exception:
        pass
    return index

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/matchmake")
def matchmake(req: MatchmakeRequest):
    # 1) Infer price from conversation (int)
    price = infer_price_from_messages(req.conversation)
    if price is None:
        raise HTTPException(status_code=400, detail="Could not infer price from conversation.")

    # 2) Load prices and find closest N
    try:
        prices = load_prices(PRICES_PATH)
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="prices.json not found. Generate it first.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load prices: {e}")

    limit = req.limit or 3
    matches = closest_prices(prices, price, limit)

    url_index = build_url_index()
    enriched = []
    for m in matches:
        pid = m.get("id")
        m_with_url = {**m, "url": url_index.get(pid)}
        enriched.append(m_with_url)

    # Format a friendly response
    properties = []
    for m in enriched:
        properties.append({
            "property_id": m.get("id"),
            "monthly_rent": f"£{m.get('price'):,}",
            "price_difference": f"£{m.get('diff'):,}",
            "listing_url": m.get("url") or "URL not available"
        })

    return {
        "message": f"Based on your budget of £{price:,} per month, here are your top {len(properties)} matches:",
        "inferred_budget": f"£{price:,} pcm",
        "matches": properties
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)