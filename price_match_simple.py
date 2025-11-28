import json
import os
from typing import List, Dict, Any

def load_prices(path: str) -> List[Dict[str, Any]]:
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError('prices.json must be a list of {id, price} objects')
    cleaned = []
    for row in data:
        if isinstance(row, dict) and 'price' in row:
            try:
                cleaned.append({'id': str(row.get('id', '')), 'price': int(row['price'])})
            except Exception:
                continue
    return cleaned

def closest_prices(prices: List[Dict[str, Any]], target: int, limit: int = 3) -> List[Dict[str, Any]]:
    scored = []
    for p in prices:
        diff = abs(p['price'] - target)
        scored.append((diff, p['price'], p['id']))
    scored.sort(key=lambda x: (x[0], x[1], x[2]))
    return [{'id': pid, 'price': price, 'diff': diff} for diff, price, pid in scored[:limit]]

if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description='Find closest prices to a given target.')
    ap.add_argument('--prices', default='data/prices.json', help='Path to prices.json [{id, price}, ...]')
    ap.add_argument('--target', type=int, required=True, help='Target monthly price (pcm)')
    ap.add_argument('--limit', type=int, default=3, help='Number of closest results to return')
    args = ap.parse_args()

    prices = load_prices(args.prices)
    results = closest_prices(prices, args.target, args.limit)
    print(json.dumps({'target_price': args.target, 'results': results}, indent=2))