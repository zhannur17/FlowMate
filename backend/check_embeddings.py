import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv(Path(__file__).parent / ".env")

client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"]
)

print("Available embedding models:\n")

for model in client.models.list():
    actions = model.supported_actions or []

    if "embedContent" in actions:
        print(model.name)

print("\nCheck completed!")