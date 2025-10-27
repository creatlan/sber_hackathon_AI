import os
from typing import List

import load_dotenv
from openai import OpenAI


class GigaChat:
    def __init__(self):
        load_dotenv.load_dotenv()

        api_key = os.environ["CLOUD_API"]
        url = "https://foundation-models.api.cloud.ru/v1"

        self.client = OpenAI(
            api_key=api_key,
            base_url=url
        )

    def send_message(self, message: str, max_tokens=100):
        response = self.client.chat.completions.create(
            model="GigaChat/GigaChat-2-Max",
            max_tokens=max_tokens,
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

    def get_schema(self, row: str) -> dict:
        prompt = f"""
        Напиши Python-слоарь для следующего типа товаров в следующем формате:
        'характеристика': значение (если строка - str, если число - int/float)
        Если есть сокращения - расшифруй, не делай вложенные структуры
        
        Обязательно только одно поле "Артикул" (2 столбца артикул не нужно, все остальные столбцы с артикулом удали)
        Обязательно поле Наименование
        Не включай поля, которые не значимы для данного типа изделия

        Пример: { {
            'Цена, руб': 'int',
            'Цвет': 'str',
            'Вес, кг': 'float'
        } }

        Используй данные: {row}

        В ответе дай только этот словарь корректный для Python, без дополнительного текста.
        """
        return eval(self.send_message(prompt, max_tokens=1000)[9:-3])

    def get_category(self, categories: list, item: str):
        prompt = f"""
        Вот список категорий: {categories}.
        К какой из этих категорий относится следующая строка лучше всего?

        Строка: {item}

        Если строка не подходит ни к одной из категорий, представь что ты работаешь в магазине электротехники
        и создай новую категорию (точное название, из профессиональной сферы) и ответь её названием (1-2 слова).
        
        Например, 'City9 Set Автоматический выключатель (АВ) B 6А 1P 4.5kA 230В' соответствует Автоматический выключатель
        
        Ответь названием одной категории
        """
        category_name = self.send_message(prompt, max_tokens=5)
        if category_name in categories:
            is_new_category = False
        else:
            is_new_category = True

        return is_new_category, category_name

    def fill_schema(self, schema: dict, row: str) -> dict:
        prompt = f"""
        Дано schema в виде словаря и строка row. Нужно создать новый словарь, где ключи из schema будут заполнены соответствующими значениями из строки row.

        Schema: {schema}
        Row: {row}

        Создай словарь, где для каждого ключа из schema будет указано соответствующее значение из строки row. Ответь только словарём Python.
        """
        return eval(self.send_message(prompt, max_tokens=1000)[9:-3])

    def choose_most_relevant(self, items: List[str]):
        prompt = ""
        return self.send_message(prompt)
