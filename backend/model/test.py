import json
from pathlib import Path

from backend.model.gigachat_io.gigachat_io import GigaChat
from backend.model.globals import db_imitation, MetaDatedIndex
from backend.model.productEmbedding.preprocessing import vectorize
from backend.model.retrival import get_neighbours

with open(Path(__file__).parent /  "schemas" / "category_schemas.json", encoding="utf-8") as f:
    schemas = json.load(f)
    for category in schemas:
        db_imitation[category] = MetaDatedIndex(len(schemas[category].keys() - set(MetaDatedIndex.dropping_cols)))

with open(Path(__file__).parent / "funny_db.json", encoding="utf-8") as file:
    data = json.load(file)
    for i, filled_schema in enumerate(data):
        vector = vectorize(filled_schema)
        category = filled_schema["category"]
        db_imitation[category].add(vector)
        db_imitation[category].meta.append(filled_schema)  # todo артикул
        print("\r", i, end="")

gigachat = GigaChat()
row = "KARAT Авт. выкл. ВА47-29 4P C 16А 4,5кА IEK"
print(db_imitation.keys())
is_new, category = gigachat.get_category(list(db_imitation.keys()), row)
if is_new:
    schema = gigachat.get_schema(row)
    db_imitation[category] = MetaDatedIndex(len(schema) - len(MetaDatedIndex.dropping_cols))
else:
    schema = schemas[category]

filled_schema = gigachat.fill_schema(schema, row)
filled_schema["category"] = category
print(category, filled_schema)
print(get_neighbours(
    filled_schema
))
