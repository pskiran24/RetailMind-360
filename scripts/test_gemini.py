
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Check your project-root .env file."
    )

# Initialize Gemini client
client = genai.Client(api_key=API_KEY)

print(f"Testing Gemini connection...")
print(f"Model: {MODEL}")

try:
    response = client.models.generate_content(
        model=MODEL,
        contents=(
            "You are assisting with RetailMind, a retail analytics platform. "
            "Reply with exactly: RetailMind Gemini connection successful."
        )
    )

    print("\nResponse:")
    print(response.text)

    print("\nGemini API connection test completed.")

except Exception as e:
    print("\nGemini API connection failed.")
    print(f"Error: {type(e).__name__}: {e}")

finally:
    client.close()
