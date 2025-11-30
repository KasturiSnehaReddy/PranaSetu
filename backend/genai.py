import google.generativeai as genai
import os
from pathlib import Path

# Load API key from .env file
env_file = Path(__file__).parent / '.env'
if env_file.exists():
    with open(env_file, 'r') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key.strip()] = value.strip()

API_KEY = os.getenv('YOUR_API_KEY', '').strip()

if not API_KEY:
    print("Error: YOUR_API_KEY not found in .env file!")
    exit(1)

# Configure the API
genai.configure(api_key=API_KEY)

# Create the model
model = genai.GenerativeModel('gemini-2.5-flash')

# Start chat session
chat = model.start_chat(history=[])

print("Welcome to Gemini Flash Terminal Chat!")
print("Type 'quit', 'exit', or 'bye' to end the conversation.")
print("=" * 60)

while True:
    user_msg = input("\nyou: ").strip()
    
    if user_msg.lower() in ['quit', 'exit', 'bye']:
        print("Goodbye!")
        break
    
    if not user_msg:
        continue
    
    try:
        response = chat.send_message(user_msg)
        print(f"flash: {response.text}")
    except Exception as e:
        print(f"Error: {e}")