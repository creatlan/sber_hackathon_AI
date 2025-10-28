import json
from pathlib import Path
from backend.bd import CollectionSDK
from backend.model.parse_file import parse_file, strictness_schema


class InitDB:
    def init_db(self):
        CollectionSDK(strictness_schema).drop()
        data = parse_file()
        db = CollectionSDK(strictness_schema)
        CollectionSDK.unique_col = "Артикул (Аналог)"
        for elem in data:
            db.create_new(elem)


if __name__ == '__main__':
    InitDB().init_db()
