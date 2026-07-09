import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from core.prompts import BILLING_PROMPT
from tools.billing_tools import (
    get_customer_profile,
    check_balances_and_loans,
    view_subscription_history,
    view_auto_renew_failures,
    view_transaction_history,
    view_active_vas
)

from core.session import session_store
from core.logger import get_logger

logger = get_logger("billing_agent")

load_dotenv()

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

def handle_billing_query(user_text: str, phone: str, session_id: str = "local_user") -> str:
    """
    Handles billing inquiries by executing read-only database tools, 
    injecting the context into the prompt, and calling Gemini to answer.
    """
    try:
        # 1. Fetch live database context
        session = session_store.get_session(session_id)
        profile_data = session.get('cached_profile')
        if not profile_data:
            profile_data = get_customer_profile(phone)
            session_store.set_cached_profile(session_id, profile_data)
            
        balance_data = check_balances_and_loans(phone)
        sub_history = view_subscription_history(phone)
        renew_failures = view_auto_renew_failures(phone)
        txn_history = view_transaction_history(phone)
        active_vas = view_active_vas(phone)
        history_context = session_store.get_history_string(session_id)
        
        # 2. Compile Context String
        db_context = f"""
{history_context}

--- DATABASE RECORDS FOR PHONE {phone} ---
PROFILE:
{profile_data}

BALANCES & LOANS:
{balance_data}

ACTIVE VALUE ADDED SERVICES (VAS):
{active_vas}

SUBSCRIPTION HISTORY:
{sub_history}

TRANSACTION & PAYMENT HISTORY:
{txn_history}

AUTO-RENEW FAILURES:
{renew_failures}
------------------------------------------
"""
        
        full_prompt = f"{db_context}\nUser Question: {user_text}"
        logger.debug(f"[{session_id}] [BILLING_AGENT] Sending Prompt: {full_prompt}")
        
        # 3. Call Gemini
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=full_prompt,
            config=types.GenerateContentConfig(
                system_instruction=BILLING_PROMPT,
                temperature=0.0,
            )
        )
        logger.debug(f"[{session_id}] [BILLING_AGENT] Raw Response: {response.text}")
        return response.text
        
    except Exception as e:
        logger.error(f"[{session_id}] [BILLING_AGENT] Error handling billing query: {e}")
        return "sorry Iam unavailable now"
