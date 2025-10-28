import json
from pathlib import Path
from backend.bd import CollectionSDK
from backend.model.gigachat_io.gigachat_io import GigaChat
from backend.model.parse_file import parse_file, strictness_schema, TARGET_FIELDS


class InitDB:
    def init_db(self):
        CollectionSDK(strictness_schema).drop()
        data = parse_file()
        db = CollectionSDK(strictness_schema)
        CollectionSDK.unique_col = GigaChat.get_unique_col(TARGET_FIELDS)
        for elem in data:
            db.create_new(elem)


if __name__ == '__main__':
    InitDB().init_db()
