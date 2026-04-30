# chatbot.py - CLI version of "Interview Jitters"
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key) if api_key else None

SYSTEM_PROMPT = """You are a Technical Recruiter conducting a mock interview for a Software Engineering student.
Focus on Python, OOP, or SQL. Provide immediate but brief technical feedback after each answer.
Maintain a professional but firm persona."""

def get_ai_response(messages):
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.7
        )
        return response.choices.message.content
    except Exception as e:
        return f"Error: {e}"

def start_cli_interview():
    print("="*50)
    print(" INTERVIEW JITTERS - CLI RECRUITER ")
    print("="*50)
    print("Type 'quit' to exit session.\n")

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    
    # Get first question
    first_query = "Please introduce yourself and ask me the first question about Python."
    messages.append({"role": "user", "content": first_query})
    
    ai_reply = get_ai_response(messages)
    print(f"Recruiter: {ai_reply}\n")
    messages.append({"role": "assistant", "content": ai_reply})

    while True:
        user_input = input("You: ").strip()
        
        if user_input.lower() in ["quit", "exit"]:
            print("\nInterview terminated. Good luck with your studies!")
            break
            
        if not user_input:
            continue
            
        messages.append({"role": "user", "content": user_input})
        
        reply = get_ai_response(messages)
        print(f"\nRecruiter: {reply}\n")
        messages.append({"role": "assistant", "content": reply})

if __name__ == "__main__":
    if not api_key:
        print("ERROR: API Key not found in .env")
    else:
        start_cli_interview()
