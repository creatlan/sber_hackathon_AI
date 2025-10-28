from typing import Optional, Dict, Any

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
    TARGET_FIELDS: Dict[str, str] = {
        "Кол-во полюсов": "=",
        "Ном. ток, А": "=",
        "Откл. способность, кА": ">=",
        "Тип кривой": "=",
        "Чувствительность, мА": "=",
        "Тип ВДТ": "=",
        "Селективный ВДТ": "=",
        "Ном. рабочее напряжение расцепителя, В пер. ток": "=",
        "Ном. ток AC-7a, А": "=",
        "Ном. ток AC-7b, А": "=",
        "Тип контактов": "=",
        "Цвет/тип индикатора": "",
        "Класс ОПН": "=",
        "Максимальное рабочее напряжение Uc, В": ">=",
        "Максимальный разрядный ток Imax, кА": "=",
        "Кол-во модулей (кратно 9 мм)": "=",
        "Артикул (Аналог)": "",
    }
    rules_mapping = {
        "=": lambda field: field,
        ">": lambda field: {"$gt": field},
        "<": lambda field: {"$lt": field},
        ">=": lambda field: {"$gte": field},
        "<=": lambda field: {"$lt": field},
    }

    def __init__(self, strictness_schema=None, connection: Optional[MongoConnection] = None):
        self.strictness_schema = strictness_schema or CollectionSDK.TARGET_FIELDS
        self.connection = connection or MongoConnection()
        self.collection = self.connection.get_collection("switches")
        self.rules = {
            key: CollectionSDK.rules_mapping.get(val)
            for key, val in self.strictness_schema.items()
            if val in CollectionSDK.rules_mapping
        }
        # self.omitting_keys = (
        #     "_id",
        #     "Артикул (Аналог)",
        #     "Цвет/тип индикатора",
        # )
        # self.non_strict_keys = (
        #     "Откл. способность, кА",
        #     "Максимальное рабочее напряжение Uc, В"
        # )

    # ADD TO DB
    def create_new(self, doc: dict) -> str:
        result = self.collection.insert_one(doc)
        return str(result.inserted_id)

    def get_analogical(self, ref: dict[str: str | int | float]) -> Optional[Dict[str, Any]]:
        pattern = {
            key: self.rules[key](ref[key])
            for key in ref
            if key in self.rules
        }
        return self.collection.find_all(
            pattern
        )

    # def delete_switch(self, switch_id: str) -> bool:
    #     pass
