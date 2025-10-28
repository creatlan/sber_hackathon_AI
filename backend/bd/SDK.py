from typing import Optional, Dict, Any, List

import numpy as np
from pymongo import MongoClient
import os
from sentence_transformers import SentenceTransformer
from sympy.printing.pytorch import torch

from sklearn.metrics.pairwise import cosine_similarity  # Используем scikit-learn

model = SentenceTransformer('all-MiniLM-L6-v1')

class MongoConnection:
    def __init__(self):
        mongo_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
        db_name = os.getenv("MONGODB_DB", "SystemeElectricProducts")
        self.client = MongoClient(mongo_uri)
        self.db = self.client[db_name]

    def get_collection(self, name: str):
        return self.db[name]


class CollectionSDK:
    name_to_token = {
        "ignore": "",
        "greater_or_equal": ">=",
        "less_or_equal": "<=",
        "greater": ">",
        "less": "<",
        "equal": "=",
    }

    unique_col = "Артикул (аналог)"

    rules_mapping = {
        "=": lambda field: {"$eq": field},
        ">": lambda field: {"$gt": field},
        "<": lambda field: {"$lt": field},
        ">=": lambda field: {"$gte": field},
        "<=": lambda field: {"$lte": field},
    }
    rules = None
    product_vectors = []

    def __init__(self, strictness_schema: list[dict[str, str]] = None, connection: Optional[MongoConnection] = None):
        self.unique_col = CollectionSDK.unique_col
        self.connection = connection or MongoConnection()
        self.collection = self.connection.get_collection("switches")
        if not strictness_schema and self.rules:
            return
        strictness_schema = {
            rule["name"]: CollectionSDK.name_to_token[rule["rule"]]
            for rule in strictness_schema
            if "name" in rule
               and "rule" in rule
               and CollectionSDK.name_to_token[rule["rule"]] != ""
        }
        CollectionSDK.rules = {
            key: CollectionSDK.rules_mapping[val]
            for key, val in strictness_schema.items()
            if val in CollectionSDK.rules_mapping
        }

    # ADD TO DB
    def create_new(self, doc: dict) -> str:
        result = self.collection.insert_one(doc)
        normalized_vector = self.preprocess(doc) / np.linalg.norm(self.preprocess(doc))
        CollectionSDK.product_vectors.append(normalized_vector.reshape(1, -1)[0])
        return result.inserted_id

    def get_analogical(self, ref: dict[str, str | int | float], limit: int = 6) -> List[Dict[str, Any]]:
        # Получаем векторное представление для референсного товара (выполняется один раз)
        ref_vector = self.preprocess(ref) / np.linalg.norm(self.preprocess(ref))

        # Извлекаем все товары из базы
        all_products = list(self.collection.find({}))

        # Преобразуем списки в NumPy массивы
        ref_vector = np.array(ref_vector).reshape(1, -1)
        product_vectors = np.array(self.product_vectors)

        # Вычисляем косинусное сходство между вектором референсного товара и векторами товаров из базы
        similarity = cosine_similarity(ref_vector, product_vectors)[0]

        # Сортируем товары по сходству и берем топ N (например, 6)
        top_indices = similarity.argsort()[-limit:][::-1]
        return [all_products[i] for i in top_indices]

    def preprocess(self, ref: dict[str, str | int | float]) -> np.ndarray:
        """Функция для преобразования характеристик товара в векторное представление."""
        ref_string = " ".join([str(ref[key]) for key in ref])  # Объединяем все характеристики товара в строку
        return model.encode([ref_string])[0]  # Получаем векторное представление

    def get_by_unique_col(self, val):
        return self.collection.find_one({self.unique_col: {"$eq": val}})

    def drop(self):
        self.collection.drop()
        CollectionSDK.product_vectors = []
        CollectionSDK.rules = None

    def delete_switch(self, switch_id: str) -> bool:
        return self.collection.delete_one({self.unique_col: switch_id}) is not None
