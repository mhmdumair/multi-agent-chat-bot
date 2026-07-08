import sys
import os
import time

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.orchestrator import execute_agent_turn

def run_multi_user_test():
    print("="*50)
    print("STARTING INTERACTIVE TEST FOR USER 1 (0777123456)")
    print("="*50)
    
    # 1. Start with greeting
    u1 = "user_1"
    msg = "Hi there"
    print(f"\n[User 1]: {msg}")
    print(f"[System]: {execute_agent_turn(msg, u1)}")
    time.sleep(15)
    
    # 2. Start question about billing
    msg = "Why did my Unlimited Blaster 1249 fail to renew?"
    print(f"\n[User 1]: {msg}")
    print(f"[System]: {execute_agent_turn(msg, u1)}")
    time.sleep(15)
    
    # 3. Give correct number and WRONG NIC
    msg = "My number is 0777123456 and my NIC is 999999999V"
    print(f"\n[User 1]: {msg}")
    print(f"[System]: {execute_agent_turn(msg, u1)}")
    time.sleep(15)
    
    # 4. Give correct ID (It should process and answer the original question)
    msg = "Oops, my number is 0777123456 and my real NIC is 962441524V"
    print(f"\n[User 1]: {msg}")
    print(f"[System]: {execute_agent_turn(msg, u1)}")
    time.sleep(15)
    
    # 5. Ask follow-up question (should not ask for NIC)
    msg = "What is my current wallet balance?"
    print(f"\n[User 1]: {msg}")
    print(f"[System]: {execute_agent_turn(msg, u1)}")
    time.sleep(15)
    
    # 6. Payment flow (User 1 activating package)
    msg = "I want to activate the Unlimited Blaster 1249 package."
    print(f"\n[User 1]: {msg}")
    print(f"[System]: {execute_agent_turn(msg, u1)}")
    time.sleep(15)
    
    
    print("\n\n" + "="*50)
    print("STARTING INTERACTIVE TEST FOR USER 2 (0777333444)")
    print("="*50)
    
    u2 = "user_2"
    
    # User 2 flow
    msg = "Hello"
    print(f"\n[User 2]: {msg}")
    print(f"[System]: {execute_agent_turn(msg, u2)}")
    time.sleep(15)
    
    msg = "Do I have an active loan?"
    print(f"\n[User 2]: {msg}")
    print(f"[System]: {execute_agent_turn(msg, u2)}")
    time.sleep(15)
    
    msg = "Here is my number 0777333444 and my NIC is 950811223V"
    print(f"\n[User 2]: {msg}")
    print(f"[System]: {execute_agent_turn(msg, u2)}")
    time.sleep(15)
    
    msg = "What package do I currently have?"
    print(f"\n[User 2]: {msg}")
    print(f"[System]: {execute_agent_turn(msg, u2)}")
    time.sleep(15)
    
    # Payment Flow (User 2 paying off loan)
    msg = "I want to pay off my loan of Rs. 159.00"
    print(f"\n[User 2]: {msg}")
    print(f"[System]: {execute_agent_turn(msg, u2)}")
    time.sleep(15)

if __name__ == "__main__":
    run_multi_user_test()
