import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from core.prompts import PAYMENT_PROMPT
from tools.payment_tools import pay_off_loan, activate_package

load_dotenv()

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def handle_payment_query(user_text: str, phone: str) -> str:
    """
    Handles payment inquiries by using Gemini Function Calling to execute 
    transactional database tools.
    """
    try:
        # Wrap tools to automatically inject the authenticated phone number
        def tool_pay_off_loan(amount_to_pay: float) -> str:
            """Deducts the specified amount from the user's wallet to pay off an active loan."""
            return pay_off_loan(phone, amount_to_pay)
            
        def tool_activate_package(pkg_id: str) -> str:
            """Activates a specific package for the user, deducting the price from their wallet. pkg_id is exactly the string ID of the package."""
            return activate_package(phone, pkg_id)
            
        # Using chat session because it natively handles automatic function execution round-trips
        chat = client.chats.create(
            model='gemini-2.5-flash',
            config=types.GenerateContentConfig(
                system_instruction=PAYMENT_PROMPT,
                temperature=0.0,
                tools=[tool_pay_off_loan, tool_activate_package]
            )
        )
        
        response = chat.send_message(user_text)
        return response.text
        
    except Exception as e:
        print(f"Error handling payment query: {e}")
        return "I apologize, but I am having trouble processing your payment request right now."
