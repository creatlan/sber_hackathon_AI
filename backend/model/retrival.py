from backend.model.globals import db_imitation
from backend.model.productEmbedding.preprocessing import vectorize

def neighbours(data: dict[str, any]):
    vector = vectorize(data)
    res = db_imitation[data["category"]].search(vector, k=20)[1]
    res = res[0]
    print(res)
    return [db_imitation[data["category"]].meta[i] for i in res]
