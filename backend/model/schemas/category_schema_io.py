import json
import os


class CategorySchemaIO:
    file_path = os.path.join(os.path.dirname(__file__), "category_schemas.json")

    @staticmethod
    def get_data() -> dict[str, dict]:
        with open(CategorySchemaIO.file_path, encoding="utf-8") as json_file:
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
