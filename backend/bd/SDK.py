from typing import Optional, Dict, Any, List

from pymongo import MongoClient
import os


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
               and CollectionSDK.name_to_token[rule["rule"]]!=""
        }
        CollectionSDK.rules = {
            key: CollectionSDK.rules_mapping[val]
            for key, val in strictness_schema.items()
            if val in CollectionSDK.rules_mapping
        }

    # ADD TO DB
    def create_new(self, doc: dict) -> str:
        result = self.collection.insert_one(doc)
        return str(result.inserted_id)

    def get_analogical(self, ref: dict[str, str | int | float]) -> List[Dict[str, Any]]:
        pattern = {
            feature_name: self.rules[feature_name](val)
            for feature_name, val in ref.items()
            if feature_name in self.rules
        }
        return list(self.collection.find(
            pattern
        ))

    def get_by_unique_col(self, val):
        return self.collection.find_one({self.unique_col: {"$eq": val}})

    def drop(self):
        self.collection.drop()
        CollectionSDK.rules = None

    # def delete_switch(self, switch_id: str) -> bool:
    #     pass
