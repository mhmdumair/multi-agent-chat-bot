import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.general_agent import handle_general_query

def test_general():
    test_prompts = [
        "Hello, how are you?",
        "What is the capital of France?",
        "Can you write a python script for me?",
        "What kind of telecom services do you offer?"
    ]
    
    print("Testing General Agent Logic...\n")
    for prompt in test_prompts:
        print(f"User Prompt: '{prompt}'")
        response = handle_general_query(prompt)
        print(f"Agent Response: {response}\n")
        print("-" * 40 + "\n")
        
if __name__ == "__main__":
    test_general()
