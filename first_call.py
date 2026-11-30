import os
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=500,
    messages=[
        {"role": "user", "content": "Mujhe 3 line mein bata do ki API kya hoti hai."}
    ],
)

print(response.content[0].text)