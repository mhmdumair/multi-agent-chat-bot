import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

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
        import re

        if not session_store.sessions[session_id].get('temp_raw_phone_msg'):
            # This is their first response (the phone number)
            phone_match = re.search(r'(07\d{8})', user_text)
            if phone_match:
                session_store.sessions[session_id]['temp_raw_phone_msg'] = phone_match.group(1)
                return "Thank you. For security purposes, please provide your National Identity Card (NIC) number."
            else:
                # User typed conversational text instead of a phone number. Cancel auth and fall through to General Agent.
                session_store.sessions[session_id]['awaiting_auth'] = False
                session_store.sessions[session_id]['temp_raw_phone_msg'] = None
                session_store.sessions[session_id]['pending_intent'] = None
                session_store.sessions[session_id]['pending_query'] = None
        else:
            # This is their second response (the NIC)
            current_phone = session_store.sessions[session_id]['temp_raw_phone_msg']
            nic_match = re.search(r'(\d{9}[vV]|\d{12})', user_text)
            
            if not nic_match:
                # User typed conversational text instead of a NIC. Cancel auth and fall through.
                session_store.sessions[session_id]['awaiting_auth'] = False
                session_store.sessions[session_id]['temp_raw_phone_msg'] = None
                session_store.sessions[session_id]['pending_intent'] = None
                session_store.sessions[session_id]['pending_query'] = None
            else:
                current_nic = nic_match.group(1).upper()
                
                is_valid = verify_customer_identity(current_phone, current_nic)
                if is_valid:
                    logger.info(f"[{session_id}] [AUTH] Successfully authenticated {current_phone} with NIC {current_nic}")
                    session_store.set_authenticated(session_id, current_phone, current_nic)
                    
                    # Cleanup temp
                    session_store.sessions[session_id]['temp_raw_phone_msg'] = None
                    
                    # Automatically process the query they originally asked
                    pending_query = session.get('pending_query')
                    pending_intent = session.get('pending_intent')
                    if pending_query and pending_intent:
                        session_store.sessions[session_id]['pending_query'] = None
                        session_store.sessions[session_id]['pending_intent'] = None
                        
                        if pending_intent == "BILLING":
                            agent_response = handle_billing_query(pending_query, current_phone, session_id)
                            agent_response = append_attribution(agent_response, "Billing Agent")
                            session_store.add_to_history(session_id, "user", pending_query)
                            session_store.add_to_history(session_id, "ai", agent_response)
                            return f"Thank you. Your identity is verified for phone number {current_phone}.<br><br>{agent_response}"
                        elif pending_intent == "PAYMENT":
                            agent_response = handle_payment_query(pending_query, current_phone, session_id)
                            agent_response = append_attribution(agent_response, "Payment Agent")
                            session_store.add_to_history(session_id, "user", pending_query)
                            session_store.add_to_history(session_id, "ai", agent_response)
                            return f"Thank you. Your identity is verified for phone number {current_phone}.<br><br>{agent_response}"
                        
                    return f"Thank you. Your identity is verified for phone number {current_phone}. How can I assist you with your billing or payments today?"
                else:
                    logger.warning(f"[{session_id}] [AUTH] Failed authentication attempt for phone {current_phone}")
                    # Reset temp credentials on failure so they start over
                    session_store.sessions[session_id]['temp_raw_phone_msg'] = None
                    return "I'm sorry, but those credentials do not match our records. Please ensure your Phone Number and NIC are correct. Let's start over. What is your Mobile Number?"

    # 2. General Agent acts as the front door (Zero-Shot Handoff)
    session_store.update_activity(session_id)
    raw_general_response = handle_general_query(user_text, session_id)
    
    # 3. Check for Routing Tags
    intent = "GENERAL"
    cleaned_general_response = raw_general_response
    
    if "[ROUTE_TO_BILLING]" in raw_general_response:
        intent = "BILLING"
        cleaned_general_response = raw_general_response.replace("[ROUTE_TO_BILLING]", "").strip()
    elif "[ROUTE_TO_PAYMENT]" in raw_general_response:
        intent = "PAYMENT"
        cleaned_general_response = raw_general_response.replace("[ROUTE_TO_PAYMENT]", "").strip()
        
    logger.info(f"[{session_id}] [DISPATCH] Intent detected via Zero-Shot: {intent}")
    
    # Optional prefix if the general agent answered part of a compound query
    prefix = ""
    if cleaned_general_response:
        prefix = append_attribution(cleaned_general_response, "General Inquiry Agent") + "<br><br>"

    # 4. Handle Auth-Required Intents
    if intent in ["BILLING", "PAYMENT"]:
        if not session.get('is_authenticated', False):
            # Block request, enforce auth, and save their query/intent
            session_store.set_awaiting_auth(session_id, pending_query=user_text)
            session_store.sessions[session_id]['pending_intent'] = intent
            auth_msg = "To securely access your account or make a transaction, please provide your Mobile Number."
            if prefix:
                return f"{prefix}{auth_msg}"
            return auth_msg
            
        # Auth passed, proceed to respective agents
        if intent == "BILLING":
            specialized_response = handle_billing_query(user_text, session['phone'], session_id)
            if "[ROUTE_TO_PAYMENT]" in specialized_response:
                cleaned_billing_response = specialized_response.replace("[ROUTE_TO_PAYMENT]", "").strip()
                payment_response = handle_payment_query(user_text, session['phone'], session_id)
                if cleaned_billing_response:
                    cleaned_billing_response = append_attribution(cleaned_billing_response, "Billing Agent") + "<br><br>"
                payment_response = append_attribution(payment_response, "Payment Agent")
                specialized_response = f"{cleaned_billing_response}{payment_response}"
            else:
                specialized_response = append_attribution(specialized_response, "Billing Agent")
        elif intent == "PAYMENT":
            specialized_response = handle_payment_query(user_text, session['phone'], session_id)
            specialized_response = append_attribution(specialized_response, "Payment Agent")
            
        final_response = f"{prefix}{specialized_response}"
        session_store.add_to_history(session_id, "user", user_text)
        session_store.add_to_history(session_id, "ai", final_response)
        return final_response

    # 5. Pure General Intent
    final_response = append_attribution(cleaned_general_response, "General Inquiry Agent")
    session_store.add_to_history(session_id, "user", user_text)
    session_store.add_to_history(session_id, "ai", final_response)
    return final_response
