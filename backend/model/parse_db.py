import json
from time import sleep

from backend.model.file_operators.read_from_xlsx import FileReader
from backend.model.gigachat_io.gigachat_io import GigaChat
from backend.model.globals import db_imitation, MetaDatedIndex
from backend.model.productEmbedding.preprocessing import vectorize
from backend.model.schemas import CategorySchemaIO


class ParseDB:
    def __init__(self):
        self.gigachat = GigaChat()

    def init_db(self):
        # open xlsx
        file_reader = FileReader('../catalogs/Systeme_Electric3.xlsx')
        category_schema = CategorySchemaIO()
        # for each elem
        for row in file_reader:
            row : dict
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
                db_imitation[category] = MetaDatedIndex(len(schema.keys() - set(MetaDatedIndex.dropping_cols)))
            else:
                # find schema
                schema = category_schema.get_data()[category]

            # fill found schema
            filled_schema = self.gigachat.fill_schema(schema, str(row))
            filled_schema["category"] = category

            # add to db
            with open("funny_db.json", "r", encoding="utf-8") as file:
                data = json.load(file)
                data.append(filled_schema)
                db_imitation[category].add(vectorize(filled_schema))
                db_imitation[category].meta.append(filled_schema) # todo артикул
            with open("funny_db.json", "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
            print(len(data), f"{round(len(data) / 1986 * 100)}%")

ParseDB().init_db()
