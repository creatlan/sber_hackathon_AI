import os
from typing import List

from openai import OpenAI


class GigaChat:
    def __init__(self):
        api_key = os.environ["CLOUD_API"]
        url = "https://foundation-models.api.cloud.ru/v1"

        self.client = OpenAI(
            api_key=api_key,
            base_url=url
        )

    def send_message(self, message: str):
        response = self.client.chat.completions.create(
            model="GigaChat/GigaChat-2-Max",
            max_tokens=100,
            temperature=0.5,
            presence_penalty=0,
            top_p=0.95,
            messages=[
                {
                    "role": "user",
                    "content": message
                }
            ]
        )

        return response.choices[0].message.content

    def get_schema(self, row: str):
        prompt = ""
        return self.send_message(prompt)

    def get_category(self, row: str):
        prompt = ""
        return self.send_message(prompt)

    def fill_schema(self, schema: dict, row: str) -> dict:
        prompt = ""
        return self.send_message(prompt)

    def choose_most_relevant(self, items: List[str]):
        prompt = ""
        return self.send_message(prompt)
