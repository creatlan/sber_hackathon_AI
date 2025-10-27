from backend.model.globals import db_imitation
from backend.model.productEmbedding.preprocessing import vectorize

def neighbours(data: dict[str, any]):
    vector = vectorize(data)
    return db_imitation[data["category"]].search(vector, k=20)
