from functools import reduce

from backend.model.globals import db_imitation
from backend.model.productEmbedding.preprocessing import vectorize
from backend.model.schemas import CategorySchemaIO


def neighbours(data: dict[str, any]):
    vector = vectorize(data)
    res = db_imitation[data["category"]].search(vector, k=10)[1]
    res = res[0]
    return [db_imitation[data["category"]].meta[i] for i in res]


def neighbourhood_strict_cut(neighbourhood: list[dict[str, any]], query: dict[str, any]):
    category = CategorySchemaIO.get_data()[query["category"]]
    rules_intersection = reduce(
        lambda rule1, rule2: lambda doc1, doc2: rule1(doc1, doc2) and rule2(doc1, doc2),
        [(lambda doc1, doc2, field=field, rule=rule:
          rule(doc1[field], doc2[field])
          if field in doc1 and field in doc2 else lambda x, y: True)
         for field, rule in category["rules"]],
        lambda _1, _2: False
    )
    query_applied_rules = lambda doc: rules_intersection(query, doc)
    return [*filter(
        query_applied_rules,
        neighbourhood)]
