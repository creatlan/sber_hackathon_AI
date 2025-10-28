from backend.model.globals import db_imitation
from backend.model.productEmbedding.preprocessing import vectorize


def get_neighbours(data: dict[str, any], k=15):
    vector = vectorize(data)
    res = db_imitation[data["category"]].search(vector, k=k)[1]
    res = res[0]
    return [db_imitation[data["category"]].meta[i] for i in res if i != -1]
