import os

import load_dotenv
from openai import OpenAI

load_dotenv.load_dotenv()

api_key = os.environ["CLOUD_API"]
url = "https://foundation-models.api.cloud.ru/v1"

client = OpenAI(
    api_key=api_key,
    base_url=url
)

response = client.chat.completions.create(
    model="GigaChat/GigaChat-2-Max",
    max_tokens=100,
    temperature=0.5,
    presence_penalty=0,
    top_p=0.95,
    messages=[
        {
            "role": "user",
            "content":"Как написать хороший код?"
        }
    ]
)

print(response.choices[0].message.content)