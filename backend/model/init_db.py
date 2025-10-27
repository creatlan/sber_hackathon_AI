import json
from pathlib import Path

from backend.model.file_operators.read_from_xlsx import FileReader
from backend.model.gigachat_io.gigachat_io import GigaChat
from backend.model.globals import MetaDatedIndex, db_imitation
from backend.model.productEmbedding.preprocessing import vectorize
from backend.model.schemas import CategorySchemaIO


class InitDB:
    def init_db(self):
        with open(Path(__file__).parent / "funny_db.json", "r") as file:
            database = json.load(file)
        category_schema = CategorySchemaIO().get_data()

        for row in database:
            category = row["category"]
            schema = category_schema[category]
            if category not in db_imitation:
                db_imitation[category] = MetaDatedIndex(len(schema.keys() - set(MetaDatedIndex.dropping_cols)))
            db_imitation[category].add(vectorize(row))
            db_imitation[category].meta.append(row)
