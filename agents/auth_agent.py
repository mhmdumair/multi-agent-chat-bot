import os
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv
from core.prompts import AUTH_EXTRACTOR_PROMPT

load_dotenv()

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def extract_credentials(user_text: str) -> dict:
    """
    Extracts 'phone' and 'nic' from the user's text using the Gemini model.
    Returns a dictionary with keys 'phone' and 'nic'. Values are None if not found.
    """
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_text,
            config=types.GenerateContentConfig(
                system_instruction=AUTH_EXTRACTOR_PROMPT,
                temperature=0.0,
                response_mime_type="application/json",
            )
        )
        
        result = json.loads(response.text)
        return {
            "phone": result.get("phone"),
            "nic": result.get("nic")
        }
        
    except Exception as e:
        print(f"Error extracting credentials: {e}")
        return {"phone": None, "nic": None}
