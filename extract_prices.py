import os
import json
import argparse
from typing import Any, List, Dict, Optional


def load_dataset(path: str) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict) and "properties" in data:
        return data["properties"]
    if isinstance(data, list):
        return data
    raise ValueError("Unexpected JSON shape: expected list or { 'properties': [...] }")


def parse_price_to_int(price_val: Any) -> Optional[int]:
    """Extract just the numeric amount as an int from a price string/value.
    Examples: "£1,850 pcm" -> 1850,  "1850" -> 1850,  None -> None
    """
    if price_val is None:
        return None
    if isinstance(price_val, (int, float)):
        return int(price_val)
    s = str(price_val)
    digits = [ch for ch in s if ch.isdigit()]
    if not digits:
        return None
    try:
        return int("".join(digits))
    except Exception:
        return None


def extract_prices(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for p in items:
        val = parse_price_to_int(p.get("price"))
        if val is None:
            continue
        pid = p.get("id")
        out.append({
            "id": str(pid) if pid is not None else "",
            "price": val
        })
    return out


def main():
    ap = argparse.ArgumentParser(description="Extract price for each property and output [{id, price}] with price as int.")
    ap.add_argument("--in", dest="inp", default=os.getenv("RIGHTMOVE_INPUT", "data/properties/dataset_rightmove-scraper_2025-10-18_08-53-11-238.json"),
                    help="Input Rightmove JSON (list or {properties:[...]})")
    ap.add_argument("--out", dest="out", default=os.getenv("RIGHTMOVE_PRICES_OUT", "data/prices.json"),
                    help="Output JSON path for list of objects: [{id, price}]")
    args = ap.parse_args()

    items = load_dataset(args.inp)
    result = extract_prices(items)

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(f"Wrote {len(result)} price rows -> {args.out}")


if __name__ == "__main__":
    main()
