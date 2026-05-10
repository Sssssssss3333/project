import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv('GEMINI_API_KEY'),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

try:
    response = client.chat.completions.create(
        model="gemini-1.5-flash",
        messages=[{"role": "user", "content": "Hello"}]
    )
    print("SUCCESS gemini-1.5-flash:", response.choices[0].message.content)
except Exception as e:
    print("ERROR gemini-1.5-flash:", e)

try:
    response = client.chat.completions.create(
        model="gemini-1.5-flash-latest",
        messages=[{"role": "user", "content": "Hello"}]
    )
    print("SUCCESS gemini-1.5-flash-latest:", response.choices[0].message.content)
except Exception as e:
    print("ERROR gemini-1.5-flash-latest:", e)
