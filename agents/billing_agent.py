import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from core.prompts import BILLING_PROMPT
from tools.billing_tools import (
    get_customer_profile,
    check_balances_and_loans,
    view_subscription_history,
    view_auto_renew_failures
)

load_dotenv()

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def handle_billing_query(user_text: str, phone: str) -> str:
    """
    Handles billing inquiries by executing read-only database tools, 
    injecting the context into the prompt, and calling Gemini to answer.
    """
    try:
        # 1. Fetch live database context
        profile_data = get_customer_profile(phone)
        balance_data = check_balances_and_loans(phone)
        sub_history = view_subscription_history(phone)
        renew_failures = view_auto_renew_failures(phone)
        
        # 2. Compile Context String
        db_context = f"""
--- DATABASE RECORDS FOR PHONE {phone} ---
PROFILE:
{profile_data}

BALANCES & LOANS:
{balance_data}

SUBSCRIPTION HISTORY:
{sub_history}

AUTO-RENEW FAILURES:
{renew_failures}
------------------------------------------
"""
        
        # 3. Call Gemini
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=f"{db_context}\nUser Question: {user_text}",
            config=types.GenerateContentConfig(
                system_instruction=BILLING_PROMPT,
                temperature=0.0,
            )
        )
        return response.text
        
    except Exception as e:
        print(f"Error handling billing query: {e}")
        return "I apologize, but I am having trouble accessing your billing records right now."
