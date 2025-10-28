from typing import Optional, Dict, Any

from pymongo import MongoClient
import os

class MongoConnection:
    def __init__(self, url="mongodb://localhost:27017/"):
        mongo_uri = os.getenv("MONGODB_URI", url)
        db_name = os.getenv("MONGODB_DB", "electricity")
        self.client = MongoClient(mongo_uri)
        self.db = self.client[db_name]

    def get_collection(self, name: str):
        return self.db[name]


class SwitchesSDK:
    TARGET_FIELDS: Dict[str, str] = {
        "Кол-во полюсов": "str",
        "Ном. ток, А": "int",
        "Откл. способность, кА": "float",
        "Тип кривой": "str",
        "Чувствительность, мА": "int",
        "Тип ВДТ": "str",
        "Селективный ВДТ": "bool",
        "Ном. рабочее напряжение расцепителя, В пер. ток": "int",
        "Ном. ток AC-7a, А": "int",
        "Ном. ток AC-7b, А": "int",
        "Тип контактов": "str",
        "Цвет/тип индикатора": "str",
        "Класс ОПН": "str",
        "Максимальное рабочее напряжение Uc, В": "int",
        "Максимальный разрядный ток Imax, кА": "float",
        "Кол-во модулей (кратно 9 мм)": "int",
        "Артикул (Аналог)": "str",
    }

    def __init__(self, connection: Optional[MongoConnection] = None):
        self.connection = connection or MongoConnection()
        self.collection = self.connection.get_collection("switches")
        self.omitting_keys = ("_id", "Артикул (Аналог)", "Цвет/тип индикатора", )
        self.non_strict_keys = ("Откл. способность, кА", "Максимальное рабочее напряжение Uc, В")

    # ADD TO DB
    def create_new(self, doc: dict) -> str:
        result = self.collection.insert_one(doc)
        return str(result.inserted_id)

    def get_analogical(self, ref: dict[str: str | int | float]) -> Optional[Dict[str, Any]]:
        pattern = {key: ref[key] for key in ref if ref[key]}
        for key in self.omitting_keys:
            if key in ref:
                del pattern[key]
        for key in self.non_strict_keys:
            if key in ref:
                pattern[key] = {"$gte": ref[key]}
        return self.collection.find_all(
            pattern
        )

    # def delete_switch(self, switch_id: str) -> bool:
    #     pass
