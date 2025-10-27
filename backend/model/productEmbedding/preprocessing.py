import numpy as np

from backend.model.schemas import CategorySchemaIO

def simple_representation(data) -> float:
    if isinstance(data, str):
        return sum(256 ** (len(data) - i) + ch for i, ch in enumerate(data))
    return float(data)


def vectorize(data: dict[str, any]):
    schema = CategorySchemaIO.get_data()[data["category"]]
    result = np.zeros(len(schema), dtype=float)
    for i, column in enumerate(schema):
        if column not in data:
            result[i] = 0
            continue
        result[i] = simple_representation(data[column])
    # todo normalize vector
    return result
