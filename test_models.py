import os
from dotenv import load_dotenv
from google import genai
load_dotenv()
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

models_to_test = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash-lite-preview-02-05",
    "gemini-1.5-flash",
    "gemini-2.0-flash-lite"
]

for m in models_to_test:
    try:
        response = client.models.generate_content(
            model=m,
            contents="Say hi"
        )
        print(f"Model {m} works! Response: {response.text.strip()}")
    except Exception as e:
        print(f"Model {m} failed: {e}")
