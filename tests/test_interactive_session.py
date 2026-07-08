import sys
import os
from unittest.mock import patch, MagicMock

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.orchestrator import execute_agent_turn

def mock_generate_content(*args, **kwargs):
    prompt = str(kwargs.get('contents', ''))
    
    # Handle the fact that system_instruction might be passed inside GenerateContentConfig
    config = kwargs.get('config')
    sys_inst = str(getattr(config, 'system_instruction', ''))
    
    mock_resp = MagicMock()
    
    # 1. Router Agent Mock
    if "central routing agent" in sys_inst:
        if "renew" in prompt or "balance" in prompt or "loan" in prompt or "package" in prompt:
            mock_resp.text = '{"intent": "BILLING"}'
        else:
            mock_resp.text = '{"intent": "GENERAL"}'
            
    # 2. Auth Agent Mock
    elif "security extraction agent" in sys_inst:
        if "0777123456" in prompt and "999999999V" in prompt:
            mock_resp.text = '{"phone": "0777123456", "nic": "999999999V"}'
        elif "962441524V" in prompt:
            mock_resp.text = '{"phone": "0777123456", "nic": "962441524V"}'
        elif "0777333444" in prompt and "950811223V" in prompt:
            mock_resp.text = '{"phone": "0777333444", "nic": "950811223V"}'
        else:
            mock_resp.text = '{"phone": null, "nic": null}'
            
    # 3. General Agent Mock
    elif "General Inquiry Agent" in sys_inst:
        mock_resp.text = "Hello! I am the General Agent."
        
    # 4. Billing Agent Mock
    elif "Billing Agent" in sys_inst:
        # We can see if DB context injected by checking prompt
        if "wallet balance" in prompt:
            mock_resp.text = "Your current wallet balance is Rs. 0.00."
        elif "active loan" in prompt:
            mock_resp.text = "Yes, you have an active loan of Rs. 159.00 due."
        elif "What package" in prompt:
            mock_resp.text = "You currently have the Unlimited Blaster 399 package active."
        else:
            mock_resp.text = "Your package failed to renew because of INSUFFICIENT_WALLET_BALANCE."
            
    return mock_resp

def run_multi_user_test():
    # Patch all the client instances across the project to use the mock
    with patch('agents.router_agent.client') as mock_router, \
         patch('agents.general_agent.client') as mock_general, \
         patch('agents.auth_agent.client') as mock_auth, \
         patch('agents.billing_agent.client') as mock_billing:
             
        mock_router.models.generate_content.side_effect = mock_generate_content
        mock_general.models.generate_content.side_effect = mock_generate_content
        mock_auth.models.generate_content.side_effect = mock_generate_content
        mock_billing.models.generate_content.side_effect = mock_generate_content
        
        print("="*50)
        print("STARTING INTERACTIVE TEST FOR USER 1 (0777123456)")
        print("="*50)
        
        u1 = "user_1"
        
        msg = "Hi there"
        print(f"\n[User 1]: {msg}")
        print(f"[System]: {execute_agent_turn(msg, u1)}")
        
        msg = "Why did my Unlimited Blaster 1249 fail to renew?"
        print(f"\n[User 1]: {msg}")
        print(f"[System]: {execute_agent_turn(msg, u1)}")
        
        msg = "My number is 0777123456 and my NIC is 999999999V"
        print(f"\n[User 1]: {msg}")
        print(f"[System]: {execute_agent_turn(msg, u1)}")
        
        msg = "Oops, my real NIC is 962441524V"
        print(f"\n[User 1]: {msg}")
        print(f"[System]: {execute_agent_turn(msg, u1)}")
        
        msg = "What is my current wallet balance?"
        print(f"\n[User 1]: {msg}")
        print(f"[System]: {execute_agent_turn(msg, u1)}")
        
        print("\n\n" + "="*50)
        print("STARTING INTERACTIVE TEST FOR USER 2 (0777333444)")
        print("="*50)
        
        u2 = "user_2"
        
        msg = "Hello"
        print(f"\n[User 2]: {msg}")
        print(f"[System]: {execute_agent_turn(msg, u2)}")
        
        msg = "Do I have an active loan?"
        print(f"\n[User 2]: {msg}")
        print(f"[System]: {execute_agent_turn(msg, u2)}")
        
        msg = "Here is my number 0777333444 and my NIC is 950811223V"
        print(f"\n[User 2]: {msg}")
        print(f"[System]: {execute_agent_turn(msg, u2)}")
        
        msg = "What package do I currently have?"
        print(f"\n[User 2]: {msg}")
        print(f"[System]: {execute_agent_turn(msg, u2)}")

if __name__ == "__main__":
    run_multi_user_test()
