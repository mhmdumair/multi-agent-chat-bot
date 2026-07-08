import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from core.prompts import GENERAL_PROMPT

load_dotenv()

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def handle_general_query(user_text: str) -> str:
    """
    Handles general inquiries and greetings using the GENERAL_PROMPT.
    Politely refuses to answer unrelated topics.
    """
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_text,
            config=types.GenerateContentConfig(
                system_instruction=GENERAL_PROMPT,
                temperature=0.7,
            )
        )
        return response.text
        
    except Exception as e:
        print(f"Error handling general query: {e}")
        return "I apologize, but I am having trouble connecting right now."
