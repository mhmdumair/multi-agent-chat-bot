import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from core.prompts import PAYMENT_PROMPT
from tools.payment_tools import pay_off_loan, activate_package, activate_package_on_loan
from tools.general_tools import get_full_catalog
from core.session import session_store
from core.logger import get_logger

logger = get_logger("payment_agent")

load_dotenv()

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def handle_payment_query(user_text: str, phone: str, session_id: str = "local_user") -> str:
    """
    Handles payment inquiries by using Gemini Function Calling to execute 
    transactional database tools.
    """
    try:
        history_context = session_store.get_history_string(session_id)
        
        # Wrap tools to automatically inject the authenticated phone number
        def tool_pay_off_loan(amount_to_pay: float) -> str:
            """Deducts the specified amount from the user's wallet to pay off an active loan."""
            return pay_off_loan(phone, amount_to_pay)
            
        def tool_activate_package(pkg_id: str) -> str:
            """Activates a specific package for the user, deducting the price from their wallet. pkg_id is exactly the string ID of the package."""
            return activate_package(phone, pkg_id)
            
        def tool_activate_package_on_loan(pkg_id: str) -> str:
            """Activates a package on an emergency loan. Use this ONLY if the user has insufficient wallet balance AND agreed to take a loan."""
            return activate_package_on_loan(phone, pkg_id)
            
        # Using chat session because it natively handles automatic function execution round-trips
        chat = client.chats.create(
            model='gemini-2.5-flash',
            config=types.GenerateContentConfig(
                system_instruction=PAYMENT_PROMPT,
                temperature=0.0,
                tools=[tool_pay_off_loan, tool_activate_package, tool_activate_package_on_loan]
            )
        )
        
        history_context = session_store.get_history_string(session_id)
        catalog = get_full_catalog()
        
        prompt_with_history = f"""{history_context}
--- AVAILABLE PRODUCT CATALOG ---
{catalog}
---------------------------------

User Request: {user_text}"""
        logger.debug(f"[{session_id}] [PAYMENT_AGENT] Sending Prompt: {prompt_with_history}")
        response = chat.send_message(f"[System: The user's verified phone number is {phone}]\n\n{prompt_with_history}")
        logger.debug(f"[{session_id}] [PAYMENT_AGENT] Raw Response: {response.text}")
        return response.text
        
    except Exception as e:
        logger.error(f"[{session_id}] [PAYMENT_AGENT] Error handling payment query: {e}")
        return "sorry Iam unavailable now"
