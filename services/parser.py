import json
from google import genai
from google.genai import types
from config import GEMINI_API_KEY, GEMINI_MODEL

client = genai.Client(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = """
You are an AI Address Parsing Agent.

Your job is to analyze Indian addresses and return ONLY valid JSON.

Extract these fields:

{
  "house_number":"",
  "building":"",
  "street":"",
  "landmark":"",
  "locality":"",
  "city":"",
  "district":"",
  "state":"",
  "pincode":"",
  "country":"India",
  "confidence":0,
  "reasoning":""
}

Rules:

1. Return ONLY JSON.
2. confidence must be between 0 and 100.
3. reasoning should be one short sentence.
4. If a value is missing use "".
"""

def parse_address(address):

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=SYSTEM_PROMPT + "\n\nAddress:\n" + address,
        config=types.GenerateContentConfig(
            temperature=0,
            response_mime_type="application/json"
        )
    )

    try:
        result = json.loads(response.text)
        return result

    except Exception:

        return {
            "house_number":"",
            "building":"",
            "street":"",
            "landmark":"",
            "locality":"",
            "city":"",
            "district":"",
            "state":"",
            "pincode":"",
            "country":"India",
            "confidence":0,
            "reasoning":"Unable to parse."
        }