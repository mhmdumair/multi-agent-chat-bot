import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.orchestrator import execute_agent_turn
from core.session import session_store

def test_session_management():
    print("Testing Session Management & Authentication...")
    
    print("\n[User]: Hello")
    print(f"[System]: {execute_agent_turn('Hello')}")
    
    print("\n[User]: What is my balance?")
    print(f"[System]: {execute_agent_turn('What is my balance?')}")
    
    print("\n[User]: My phone is 0777123456 and NIC is 999999999")
    print(f"[System]: {execute_agent_turn('My phone is 0777123456 and NIC is 999999999')}")
    
    print("\n[User]: My phone is 0777123456 and NIC is 198533210948")
    print(f"[System]: {execute_agent_turn('My phone is 0777123456 and NIC is 198533210948')}")
    
    print("\n[User]: Check my balance now.")
    print(f"[System]: {execute_agent_turn('Check my balance now.')}")
    
    print("\n--- Simulating 6 minutes of inactivity ---")
    session_store.timeout_seconds = -1 # Force immediate timeout for testing
    
    print("\n[User]: Check my balance again.")
    print(f"[System]: {execute_agent_turn('Check my balance again.')}")

if __name__ == "__main__":
    test_session_management()
