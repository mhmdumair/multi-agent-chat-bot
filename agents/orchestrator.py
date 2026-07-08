import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.router_agent import route_intent
from agents.general_agent import handle_general_query
from agents.auth_agent import extract_credentials
from agents.billing_agent import handle_billing_query
from agents.payment_agent import handle_payment_query
from core.session import session_store
from tools.billing_tools import verify_customer_identity

def execute_agent_turn(user_text: str, session_id: str = "local_user") -> str:
    """
    The main kernel for processing user input. 
    Handles routing, authentication, and dispatching to specific agents.
    """
    session = session_store.get_session(session_id)
    
    # 1. Check if waiting for credentials
    if session.get('awaiting_auth', False):
        creds = extract_credentials(user_text)
        
        if creds['phone'] and creds['nic']:
            is_valid = verify_customer_identity(creds['phone'], creds['nic'])
            if is_valid:
                session_store.set_authenticated(session_id, creds['phone'], creds['nic'])
                
                # Automatically process the query they originally asked
                pending_query = session.get('pending_query')
                if pending_query:
                    # Clear pending query
                    session_store.sessions[session_id]['pending_query'] = None
                    
                    intent = route_intent(pending_query)
                    if intent == "BILLING":
                        agent_response = handle_billing_query(pending_query, creds['phone'])
                        return f"Thank you. Your identity is verified for phone number {creds['phone']}.\n\n{agent_response}"
                    elif intent == "PAYMENT":
                        agent_response = handle_payment_query(pending_query, creds['phone'])
                        return f"Thank you. Your identity is verified for phone number {creds['phone']}.\n\n{agent_response}"
                    
                return f"Thank you. Your identity is verified for phone number {creds['phone']}. How can I assist you with your billing or payments today?"
            else:
                return "I'm sorry, but those credentials do not match our records. Please ensure your Phone Number and NIC are correct."
        else:
            return "I couldn't detect both your phone number and NIC. Please provide both clearly."

    # 2. Normal Routing
    intent = route_intent(user_text)
    
    # 3. Handle General Intent directly (No auth required)
    if intent == "GENERAL":
        session_store.update_activity(session_id)
        return handle_general_query(user_text)
        
    # 4. Handle BILLING and PAYMENT (Auth Required)
    if intent in ["BILLING", "PAYMENT"]:
        if not session.get('is_authenticated', False):
            # Block request, enforce auth, and save their query
            session_store.set_awaiting_auth(session_id, pending_query=user_text)
            return "For your security, I need to verify your identity before accessing billing or payment information. Could you please provide your Mobile Number and National Identity Card (NIC) number?"
            
        # Auth passed, proceed to respective agents
        session_store.update_activity(session_id)
        if intent == "BILLING":
            return handle_billing_query(user_text, session['phone'])
        elif intent == "PAYMENT":
            return handle_payment_query(user_text, session['phone'])

    return "I'm not sure how to handle that request."
