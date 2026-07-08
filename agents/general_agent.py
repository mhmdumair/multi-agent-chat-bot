import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from core.prompts import GENERAL_PROMPT
from tools.general_tools import get_full_catalog

from core.session import session_store
from core.logger import get_logger

logger = get_logger("general_agent")

load_dotenv()

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def handle_general_query(user_text: str, session_id: str = "local_user") -> str:
    """
    Handles general non-authenticated queries (like catalog info and greetings).
    """
    try:
        catalog_context = get_full_catalog()
        history_context = session_store.get_history_string(session_id)
        
        db_context = f"""
{history_context}

--- AVAILABLE PRODUCT CATALOG ---
{catalog_context}
---------------------------------
"""

        full_prompt = f"{db_context}\nUser Question: {user_text}"
        logger.debug(f"[{session_id}] [GENERAL_AGENT] Sending Prompt: {full_prompt}")
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=full_prompt,
            config=types.GenerateContentConfig(
                system_instruction=GENERAL_PROMPT,
                temperature=0.0,
            )
        )
        
        logger.debug(f"[{session_id}] [GENERAL_AGENT] Raw Response: {response.text}")
        return response.text
        
    except Exception as e:
        logger.error(f"[{session_id}] [GENERAL_AGENT] Error handling general query: {e}")
        return "sorry Iam unavailable now"
