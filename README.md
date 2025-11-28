# Tenant Matchmaking API

A simple FastAPI service that matches tenants to rental properties based on budget preferences extracted from conversation history.

## Overview

- **Input**: Conversation messages (e.g., "Budget up to £4,500 pcm, prefer EC1, terrace and lift")
- **Output**: Top 3 closest matching properties by monthly rent with Rightmove listing URLs

## Features

- Uses Gemini API to infer budget from natural language
- Matches properties by price proximity
- Returns property IDs, monthly rent, price differences, and listing URLs
- Human-friendly formatted responses

## Data Notice

**Note**: This repository does not include the scraped Rightmove property dataset or conversation data due to data usage restrictions. Only the extracted `prices.json` index is included for demonstration purposes. To run this project with your own data:

1. Obtain your own property dataset in the expected JSON format
2. Place it in `data/properties/`
3. Run the extraction script to generate `prices.json`

## Setup

1. **Clone and navigate to project**
   ```bash
   cd /home/jcc525/Documents/Work/Misc/InterviewPrep
   ```

2. **Create virtual environment and install dependencies**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Configure environment**
   
   Create a `.env` file with your API key:
   ```
   GEMINI_API_KEY=your-gemini-api-key-here
   GEMINI_MODEL=models/gemini-2.5-flash
   RIGHTMOVE_INPUT=data/properties/your-property-dataset.json
   RIGHTMOVE_OUTPUT=data/cleaned_properties_api_only.json
   PRICES_JSON=data/prices.json
   ```

4. **Prepare your data** (if using your own dataset)
   
   Place your property dataset JSON in `data/properties/` and generate the price index:
   ```bash
   python extract_prices.py --in data/properties/your-property-dataset.json --out data/prices.json
   ```
   
   Expected property JSON format:
   ```json
   [
     {
       "id": "168257798",
       "price": "£1,850 pcm",
       "url": "https://www.rightmove.co.uk/properties/168257798#/?channel=RES_LET"
     }
   ]
   ```

## Running the API

Start the server:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

The API will be available at:
- **Interactive docs**: http://localhost:8000/docs
- **Health check**: http://localhost:8000/health

## API Endpoints

### `GET /health`
Health check endpoint.

**Response:**
```json
{
  "status": "ok"
}
```

### `POST /matchmake`
Find matching properties based on conversation.

**Request body:**
```json
{
  "conversation": ["Budget up to £4,500 pcm, prefer EC1, terrace and lift"],
  "limit": 3
}
```

**Response:**
```json
{
  "message": "Based on your budget of £4,500 per month, here are your top 3 matches:",
  "inferred_budget": "£4,500 pcm",
  "matches": [
    {
      "property_id": "168257798",
      "monthly_rent": "£4,450",
      "price_difference": "£50",
      "listing_url": "https://www.rightmove.co.uk/properties/168257798#/?channel=RES_LET"
    }
  ]
}
```

## Testing

### Using cURL
```bash
curl -s -X POST http://localhost:8000/matchmake \
  -H 'Content-Type: application/json' \
  -d '{"conversation":["Budget up to £4,500 pcm"],"limit":3}' | jq
```


## Project Structure

```
.
├── main.py                     # FastAPI application
├── infer_price.py             # Gemini-powered price inference
├── price_match_simple.py      # Price matching logic
├── extract_prices.py          # Extract prices from dataset
├── requirements.txt           # Python dependencies
├── .env.example               # Example environment variables
├── data/
│   ├── properties/           # (Not included) Place your property dataset here
│   ├── conversations/        # Place conversation data here
│   └── prices.json          # Extracted price index (included)
└── README.md
```

**Note**: Scraped property and conversation datasets are excluded from this repository. Only `prices.json` is included for reference.

## Requirements

- Python 3.10+
- FastAPI
- Uvicorn
- Google Generative AI (Gemini)
- python-dotenv

See `requirements.txt` for full list.

## Notes

- The API uses Gemini 2.5 Flash for budget inference
- Price matching is done by absolute difference (closest to target)
- Weekly prices are automatically converted to monthly (pcm)
- The `.env` file is gitignored for security
- **Data not included**: Scraped Rightmove property data is excluded from this repository due to data usage policies. You'll need to provide your own datasets in the expected format.

## License

MIT