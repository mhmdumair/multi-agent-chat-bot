import os
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv
from core.prompts import ROUTER_PROMPT
from core.logger import get_logger

logger = get_logger("router_agent")

load_dotenv()

# Initialize the Gemini client using the new SDK
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def route_intent(user_text: str) -> str:
    """
    Analyzes the user's text and returns the classified intent: 
    'BILLING', 'PAYMENT', or 'GENERAL'.
    """
    try:
        logger.debug(f"[ROUTER] Sending Prompt: {user_text}")
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_text,
            config=types.GenerateContentConfig(
                system_instruction=ROUTER_PROMPT,
                temperature=0.0,
                response_mime_type="application/json",
            )
        )
        
        # Parse the JSON response
        logger.debug(f"[ROUTER] Raw Response: {response.text}")
        result = json.loads(response.text)
        intent = result.get("intent", "GENERAL")
        
        # Ensure it's one of the valid intents
        if intent not in ["BILLING", "PAYMENT", "GENERAL"]:
            logger.warning(f"[ROUTER] Invalid intent '{intent}' returned. Defaulting to GENERAL.")
            intent = "GENERAL"
            
        return intent
        
    except Exception as e:
        logger.error(f"[ROUTER] Error routing intent: {e}")
        return "GENERAL"
