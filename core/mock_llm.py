import os
import sys

def setup_mock_if_enabled():
    if os.environ.get("USE_MOCK") != "True":
        return
        
    print("[MOCK LLM] Engine initialized. Bypassing Google API.")
    
    import google.genai as real_genai
    
    class MockResponse:
        def __init__(self, text):
            self.text = text
            
    class MockChat:
        def send_message(self, user_text):
            from tools.payment_tools import pay_off_loan, activate_package
            user_text_lower = user_text.lower()
            if "activate" in user_text_lower:
                result = activate_package("0777123456", "PKG_001")
                return MockResponse(f"I have executed the transaction: {result}")
            elif "pay off" in user_text_lower:
                # We mock with user 2's phone for loan repayment
                result = pay_off_loan("0777333444", 159.00)
                return MockResponse(f"I have executed the transaction: {result}")
            return MockResponse("Transaction mock completed.")
            
    class MockModels:
        def generate_content(self, model, contents, config=None):
            prompt = str(contents).lower()
            sys_inst = str(getattr(config, 'system_instruction', ''))
            
            # 1. Router Agent
            if "central routing agent" in sys_inst:
                if "renew" in prompt or "balance" in prompt or "loan" in prompt or "package" in prompt or "bill" in prompt or "charge" in prompt:
                    if "activate" in prompt or "pay off" in prompt or "pay" in prompt:
                        return MockResponse('{"intent": "PAYMENT"}')
                    return MockResponse('{"intent": "BILLING"}')
                return MockResponse('{"intent": "GENERAL"}')
                
            # 2. Auth Agent
            elif "security extraction agent" in sys_inst:
                import re
                import json
                phone = None
                nic = None
                
                # Check for standard phone number formats (10 digits starting with 07)
                phone_match = re.search(r'(07\d{8})', prompt)
                if phone_match:
                    phone = phone_match.group(1)
                    
                # Check for NIC (9 digits + V/v or 12 digits)
                nic_match = re.search(r'(\d{9}[v]|\d{12})', prompt)
                if nic_match:
                    nic = nic_match.group(1).upper()
                    
                return MockResponse(json.dumps({"phone": phone, "nic": nic}))
                
            # 3. General Agent
            elif "general inquiry agent" in sys_inst.lower():
                return MockResponse("Hello! I am the Mock General Agent. I can help you with basic questions!")
                
            # 4. Billing Agent
            elif "read-only billing agent" in sys_inst.lower():
                if "wallet balance" in prompt:
                    return MockResponse("Your current wallet balance is Rs. 0.00.")
                elif "active loan" in prompt:
                    return MockResponse("Yes, you have an active loan of Rs. 159.00 due.")
                elif "what package" in prompt:
                    return MockResponse("You currently have the Unlimited Blaster 399 package active.")
                else:
                    return MockResponse("Your package failed to renew because of INSUFFICIENT_WALLET_BALANCE.")
                    
            return MockResponse("Mock response generated.")
            
    class MockClient:
        def __init__(self, *args, **kwargs):
            self.models = MockModels()
            
            class ChatsMock:
                def create(self, *args, **kwargs):
                    return MockChat()
                    
            self.chats = ChatsMock()
            
    # Apply monkey patch
    real_genai.Client = MockClient
