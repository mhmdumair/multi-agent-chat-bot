import sys
import os

# Add the project root to the python path so we can import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.router_agent import route_intent

def test_router():
    test_prompts = [
        "What is my current data balance?",
        "I need to activate the Unlimited Blaster package.",
        "Hello, how are you today?",
        "Can you check if I have any active loans?",
        "I want to pay off my emergency credit."
    ]
    
    print("Testing Router Agent Logic...\n")
    for prompt in test_prompts:
        print(f"User Prompt: '{prompt}'")
        intent = route_intent(prompt)
        print(f"Routed Agent: {intent}\n")
        
if __name__ == "__main__":
    test_router()
