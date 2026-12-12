import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

load_dotenv(Path(__file__).parent / ".env")

client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"]
)

model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

print(f"Testing model: {model}")

response = client.models.generate_content(
    model=model,
    contents=(
        "You are FlowMate, an intelligent employee "
        "onboarding assistant. Create a short first-day "
        "onboarding checklist for a new software engineer."
    )
)

print("\nFlowMate response:\n")
print(response.text)
print("\nGeneration successful!")