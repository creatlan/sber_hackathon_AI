import json


class CategorySchemaIO():
    file_path = "category_schemas.json"

    @staticmethod
    def get_data() -> dict[str, dict]:
        with open(CategorySchemaIO.file_path) as json_file:
            return json.load(json_file)

    @staticmethod
    def save_schemas(data: dict[str, dict]) -> None:
        with open(CategorySchemaIO.file_path, 'w') as json_file:
            json.dump(data, json_file, indent=4)

    @staticmethod
    def add_schema(schema_name: str, schema: dict) -> None:
        data = CategorySchemaIO.get_data()
        data[schema_name] = schema
        CategorySchemaIO.save_schemas(data)
