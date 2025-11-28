import json
import os
import google.generativeai as genai
from tqdm import tqdm

# --- Configuration ---

# 1. Load your API key safely from environment variables
try:
    genai.configure(api_key=os.environ["GEMINI_API_KEY"])
except KeyError:
    print("="*50)
    print("ERROR: GEMINI_API_KEY environment variable not set.")
    print("Please run: export GEMINI_API_KEY='your-new-key'")
    print("="*50)
    exit(1)

# 2. Define your file paths
INPUT_FILE = 'data/properties/dataset_rightmove-scraper_2025-10-18_08-53-11-238.json'
OUTPUT_FILE = 'data/cleaned_properties.json' # Simplified output name

# 3. Set up the Gemini model (using your selected model)
MODEL_NAME = 'models/gemini-2.5-flash'
model = genai.GenerativeModel(MODEL_NAME)

# 4. Define the prompt for AI extraction
EXTRACTION_PROMPT_TEMPLATE = """
You are a data extraction bot. Based *only* on the full JSON object
for a single property provided below, extract the following 8 fields.

RULES:
1.  "id": Extract from the "id" field.
2.  "postcode": Combine the "outcode" and "incode" fields (e.g., "N1 0QJ").
3.  "property_type": Extract from the "propertyType" field.
4.  "price_pcm": Extract the numeric monthly price from the "price" field
    (e.g., "£1,850 pcm" becomes 1850). If not present, use null.
5.  "furnished": Extract from the "furnishType" field.
6.  "let_type": Extract from the "letType" field.
7.  "space_sq_ft": Extract the numeric square footage from the "description" text
    (e.g., "covering 327 sq. ft." becomes 327). If not mentioned, use null.
8.  "amenities": Extract a list of all amenities and features from the
    "description" text. If none, use an empty list [].

PROPERTY JSON:
{property_json_string}

Respond *only* with a valid, minified JSON object containing these 8 fields.
"""

# --- Main Script Logic ---
def main():
    try:
        with open(INPUT_FILE, 'r') as f:
            raw_properties = json.load(f)
    except Exception as e:
        print(f"FATAL ERROR: Could not read input file {INPUT_FILE}: {e}")
        return

    cleaned_properties_list = []
    print(f"--- Starting cleaning process using {MODEL_NAME} ---")

    # Loop through each property with a progress bar
    for prop in tqdm(raw_properties, desc="Cleaning Properties"):
        
        # Convert the Python dict for one property back into a JSON string
        prop_string = json.dumps(prop)
        
        # Format the prompt with the full JSON string
        prompt = EXTRACTION_PROMPT_TEMPLATE.format(property_json_string=prop_string)
        
        try:
            # Call the Gemini API
            response = model.generate_content(prompt)
            
            # Clean the response text (remove ```json ... ```)
            ai_response_text = response.text.strip().replace("```json", "").replace("```", "")
            
            # Parse the JSON string from the AI
            ai_data = json.loads(ai_response_text)
            cleaned_properties_list.append(ai_data)

        except Exception as e:
            # This catches API errors or JSON parsing errors
            print(f"\nWarning: Could not process property {prop.get('id')}: {e}")
            # print(f"Failed response text: {response.text}") # Uncomment for debugging

    # 3. Save the new, cleaned data to the output file
    with open(OUTPUT_FILE, 'w') as f:
        json.dump(cleaned_properties_list, f, indent=2)

    print(f"\n✅ Done! Cleaned {len(cleaned_properties_list)} properties.")
    print(f"New file saved to: {OUTPUT_FILE}")

# --- Run the script ---
if __name__ == "__main__":
    main()