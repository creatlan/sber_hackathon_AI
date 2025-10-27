import json

from backend.model.file_operators.load_from_xlsx import LoadFromExcel
from backend.model.file_operators.read_from_xlsx import FileReader
from backend.model.gigachat_io.gigachat_io import GigaChat
from backend.model.globals import db_imitation, MetaDatedIndex
from backend.model.productEmbedding.preprocessing import vectorize
from backend.model.schemas import CategorySchemaIO


class InitDB:
    def __init__(self):
        self.gigachat = GigaChat()

    def init_db(self):
        class MockContext:
            def __init__(self):
                pass
            def raise_event(self, name: str, obj: dict):
                pass
        self.add(FileReader('../catalogs/Systeme_Electric.xlsx'), MockContext())

    def add(self, xlsx: FileReader | LoadFromExcel, context):
        category_schema = CategorySchemaIO()
        # for each elem
        for row in xlsx:
            row: dict
            # get all categories
            categories = category_schema.get_data().keys()
            # choose category
            is_new, category = self.gigachat.get_category(list(categories), str(row))

            if is_new:
                # generate new schema
                schema = self.gigachat.get_schema(str(row))
                schema["Артикул"] = "str"
                # add it to common list
                category_schema.add_schema(category, schema)
                context.raise_event("new_schema", {"category": category, **schema})
                db_imitation[category] = MetaDatedIndex(len(schema.keys() - set(MetaDatedIndex.dropping_cols)))
            else:
                # find schema
                schema = category_schema.get_data()[category]

            # fill found schema
            filled_schema = self.gigachat.fill_schema(schema, str(row))
            filled_schema["category"] = category

            # add to db
            with open("funny_db.json", "r") as file:
                data = json.load(file)
                data.append(filled_schema)
                db_imitation[category].add(vectorize(filled_schema))
                db_imitation[category].meta.append(filled_schema) # todo артикул
            with open("funny_db.json", "w") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
            print(len(data), f"{round(len(data) / 1986 * 100)}%")
            context.raise_event("load_end", {})

InitDB().init_db()
