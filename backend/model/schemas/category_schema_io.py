import json
import os
from functools import reduce


class CategorySchemaIO:
    file_path = os.path.join(os.path.dirname(__file__), "category_schemas.json")

    @staticmethod
    def get_data() -> dict[str, dict]:
        with open(CategorySchemaIO.file_path, encoding="utf-8") as json_file:
            file = json.load(json_file)
            for category in file:
                rules = file[category]["rules"]
                for rule in rules:
                    rules[rule] = rule_to_predicate(rule)
            return json.load(json_file)

    @staticmethod
    def save_schemas(data: dict[str, dict]) -> None:
        with open(CategorySchemaIO.file_path, 'w', encoding="utf-8") as json_file:
            json.dump(data, json_file, indent=4, ensure_ascii=False)

    @staticmethod
    def add_schema(schema_name: str, schema: dict) -> None:
        data = CategorySchemaIO.get_data()
        data[schema_name] = schema
        CategorySchemaIO.save_schemas(data)


def rule_to_predicate(rule):
    mapping = {
        ">": lambda a, b: a > b,
        "<": lambda a, b: a < b,
        "=": lambda a, b: a == b,
        "-": lambda a, b: True,
    }
    return reduce(lambda a, b: lambda x, y: a(x, y) or b(x, y),
                  [mapping.get(rule_piece, lambda a, b: True) for rule_piece in rule],
                  lambda a, b: False)