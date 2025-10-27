import json
from pathlib import Path

from backend.model.gigachat_io.gigachat_io import GigaChat
from backend.model.globals import db_imitation, MetaDatedIndex
from backend.model.productEmbedding.preprocessing import vectorize
from backend.model.retrival import neighbours

with open(Path(__file__).parent /  "schemas" / "category_schemas.json", encoding="utf-8") as f:
    schemas = json.load(f)
    for category in schemas:
        db_imitation[category] = MetaDatedIndex(len(schemas[category].keys() - set(MetaDatedIndex.dropping_cols)))

with open(Path(__file__).parent / "funny_db.json", encoding="utf-8") as file:
    data = json.load(file)
    print(len(data))
    for i, filled_schema in enumerate(data):
        filled_schema["category"] = category
        vector = vectorize(filled_schema)
        db_imitation[category].add(vector)
        db_imitation[category].meta.append(filled_schema)  # todo артикул
        print("\r", i, end="")

gigachat = GigaChat()
is_new, category = gigachat.get_category(list(db_imitation.keys()), "KARAT АВДТ 32 C40 30мА тип A IEK")
if is_new:
    schema = gigachat.get_schema("KARAT АВДТ 32 C40 30мА тип A IEK")
    db_imitation[category] = MetaDatedIndex(len(schema) - len(MetaDatedIndex.dropping_cols))
else:
    schema = schemas[category]

filled_schema = gigachat.fill_schema(schema, "KARAT АВДТ 32 C40 30мА тип A IEK")
filled_schema["category"] = category
print(category, filled_schema)
print(neighbours(
    filled_schema
))
