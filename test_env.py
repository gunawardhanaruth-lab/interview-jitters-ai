from dotenv import load_dotenv
import os

# Load the .env file
load_dotenv()

# Read the API key
api_key = os.getenv("OPENAI_API_KEY")

if api_key and api_key != "your_key_here":
    print("✅ API key loaded successfully!")
    print(f"Key starts with: {api_key[:10]}...")
else:
    print("❌ API key NOT found or not configured. Check your .env file.")
