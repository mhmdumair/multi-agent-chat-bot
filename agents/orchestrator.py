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
from core.logger import get_logger

logger = get_logger("orchestrator")

def append_attribution(response: str, agent_name: str) -> str:
    return f'{response}<br><br><small style="color: #94A3B8; font-size: 0.75rem;">⚡ Handled by: {agent_name}</small>'

def execute_agent_turn(user_text: str, session_id: str = "local_user") -> str:
    """
    The main kernel for processing user input. 
    Handles routing, authentication, and dispatching to specific agents.
    """
    session = session_store.get_session(session_id)
    
    logger.info(f"[{session_id}] [USER_INPUT] {user_text}")
    
    # 1. Check if waiting for credentials
    if session.get('awaiting_auth', False):
        
        # We only send to Gemini when we have BOTH raw messages to save API quota!
        if not session_store.sessions[session_id].get('temp_raw_phone_msg'):
            # This is their first response (the phone number)
            session_store.sessions[session_id]['temp_raw_phone_msg'] = user_text
            return "Thank you. For security purposes, please provide your National Identity Card (NIC) number."
        else:
            # This is their second response (the NIC)
            raw_phone_msg = session_store.sessions[session_id]['temp_raw_phone_msg']
            raw_nic_msg = user_text
            
            import re
            
            # TRADITIONAL DB-BACKED EXTRACTION (NO LLM REQUIRED)
            # Find any 10-digit number starting with 07
            phone_match = re.search(r'(07\d{8})', raw_phone_msg)
            current_phone = phone_match.group(1) if phone_match else None
            
            # Find any 9-digit + V/v or 12-digit number
            nic_match = re.search(r'(\d{9}[vV]|\d{12})', raw_nic_msg)
            current_nic = nic_match.group(1).upper() if nic_match else None
            
            if current_phone and current_nic:
                is_valid = verify_customer_identity(current_phone, current_nic)
                if is_valid:
                    logger.info(f"[{session_id}] [AUTH] Successfully authenticated {current_phone} with NIC {current_nic}")
                    session_store.set_authenticated(session_id, current_phone, current_nic)
                    
                    # Cleanup temp
                    session_store.sessions[session_id]['temp_raw_phone_msg'] = None
                    
                    # Automatically process the query they originally asked
                    pending_query = session.get('pending_query')
                    if pending_query:
                        session_store.sessions[session_id]['pending_query'] = None
                        intent = route_intent(pending_query)
                        if intent == "BILLING":
                            agent_response = handle_billing_query(pending_query, current_phone, session_id)
                            agent_response = append_attribution(agent_response, "Billing Agent")
                            session_store.add_to_history(session_id, "user", pending_query)
                            session_store.add_to_history(session_id, "ai", agent_response)
                            return f"Thank you. Your identity is verified for phone number {current_phone}.\n\n{agent_response}"
                        elif intent == "PAYMENT":
                            agent_response = handle_payment_query(pending_query, current_phone, session_id)
                            agent_response = append_attribution(agent_response, "Payment Agent")
                            session_store.add_to_history(session_id, "user", pending_query)
                            session_store.add_to_history(session_id, "ai", agent_response)
                            return f"Thank you. Your identity is verified for phone number {current_phone}.\n\n{agent_response}"
                        
                    return f"Thank you. Your identity is verified for phone number {current_phone}. How can I assist you with your billing or payments today?"
                else:
                    logger.warning(f"[{session_id}] [AUTH] Failed authentication attempt for phone {current_phone}")
                    # Reset temp credentials on failure
                    session_store.sessions[session_id]['temp_raw_phone_msg'] = None
                    return "I'm sorry, but those credentials do not match our records. Please ensure your Phone Number and NIC are correct. Let's start over. What is your Mobile Number?"
            else:
                logger.warning(f"[{session_id}] [AUTH] Regex extraction failed for phone/NIC input")
                # Reset temp credentials if regex extraction failed
                session_store.sessions[session_id]['temp_raw_phone_msg'] = None
                return "I couldn't detect a valid Sri Lankan phone number (e.g. 0777123456) or NIC (e.g. 123456789V). Please provide your Mobile Number again."

    # 2. Normal Routing
    intent = route_intent(user_text)
    logger.info(f"[{session_id}] [DISPATCH] Intent detected: {intent}")
    
    # 3. Handle General Intent directly (No auth required)
    if intent == "GENERAL":
        session_store.update_activity(session_id)
        response = handle_general_query(user_text, session_id)
        response = append_attribution(response, "General Inquiry Agent")
        session_store.add_to_history(session_id, "user", user_text)
        session_store.add_to_history(session_id, "ai", response)
        return response
        
    # 4. Handle BILLING and PAYMENT (Auth Required)
    if intent in ["BILLING", "PAYMENT"]:
        if not session.get('is_authenticated', False):
            # Block request, enforce auth, and save their query
            session_store.set_awaiting_auth(session_id, pending_query=user_text)
            return "To identify your account, please provide your Mobile Number."
            
        # Auth passed, proceed to respective agents
        session_store.update_activity(session_id)
        if intent == "BILLING":
            response = handle_billing_query(user_text, session['phone'], session_id)
            response = append_attribution(response, "Billing Agent")
        elif intent == "PAYMENT":
            response = handle_payment_query(user_text, session['phone'], session_id)
            response = append_attribution(response, "Payment Agent")
            
        session_store.add_to_history(session_id, "user", user_text)
        session_store.add_to_history(session_id, "ai", response)
        return response

    return "I'm not sure how to handle that request."
