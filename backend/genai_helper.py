import google.generativeai as genai
import os
import sys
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
    print("Error: YOUR_API_KEY not found in .env file!", file=sys.stderr)
    sys.exit(1)

# Configure the API
genai.configure(api_key=API_KEY)

# Create the model
model = genai.GenerativeModel('gemini-2.5-flash')

# Get prompt from command line argument
if len(sys.argv) < 2:
    print("Error: No prompt provided", file=sys.stderr)
    sys.exit(1)

prompt = sys.argv[1]

try:
    # Generate response
    response = model.generate_content(prompt)
    print(response.text)
except Exception as e:
    print(f"Error: {e}", file=sys.stderr)
    sys.exit(1)
