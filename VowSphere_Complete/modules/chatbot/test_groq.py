
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


# =====================================================
# LOAD PROJECT ENVIRONMENT VARIABLES
# =====================================================

BASE_DIR = Path(__file__).resolve().parents[2]

env_path = BASE_DIR / ".env"

load_dotenv(env_path, override=True)


# =====================================================
# GROQ CONFIGURATION
# =====================================================

API_KEY = os.getenv("GROQ_API_KEY")

MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)


# =====================================================
# TEST GROQ CONNECTION
# =====================================================

def test_groq():

    print("=" * 55)
    print("          GROQ AI CONNECTION TEST")
    print("=" * 55)

    if not env_path.exists():
        print("ERROR: .env file not found!")
        print(f"Expected location: {env_path}")
        return

    if not API_KEY:
        print("ERROR: GROQ_API_KEY is missing in .env!")
        return

    print("API Key: Loaded successfully")
    print(f"Model: {MODEL}")

    try:

        client = Groq(
            api_key=API_KEY,
            timeout=45.0,
            max_retries=2,
        )

        print("\nConnecting to Groq...")

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are VowSphere AI, "
                        "a helpful wedding planning assistant."
                    ),
                },
                {
                    "role": "user",
                    "content": (
                        "Introduce yourself and explain "
                        "how you can help plan a wedding."
                    ),
                },
            ],
            temperature=0.5,
            max_tokens=300,
        )

        answer = response.choices[0].message.content

        print("\nSUCCESS! GROQ API IS WORKING.")
        print("-" * 55)
        print("AI RESPONSE:")
        print(answer)
        print("-" * 55)

        print("\nModel used:", response.model)

    except Exception as error:

        print("\nGROQ CONNECTION FAILED!")
        print("Error type:", type(error).__name__)
        print("Error message:", str(error))


# =====================================================
# RUN TEST
# =====================================================

if __name__ == "__main__":
    test_groq()
