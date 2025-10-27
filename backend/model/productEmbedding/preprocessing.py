from typing import Callable

import numpy as np

from backend.model.schemas import CategorySchemaIO

def simple_representation(data) -> float:
    if isinstance(data, str):
        return sum(256 ** (len(data) - i) + ch for i, ch in enumerate(data))
    return float(data)


def vectorize(data: dict[str, any]) -> np.ndarray[float]:
    schema = CategorySchemaIO.get_data()[data["category"]]
    result = np.zeros(len(schema), dtype=float)
    for i, column in enumerate(schema):
        if column not in data:
            result[i] = 0
            continue
        result[i] = simple_representation(data[column])
    # todo normalize vector
    return result

class Encoder:
    def __init__(self, category: str, scalers: list[Callable[[float], float]]):
        self.schema = CategorySchemaIO.get_data()[category]
        self.scalers = scalers

    def encode(self, data: dict[str, any]):
        vector = vectorize(data)
        for i, scaler in enumerate(self.scalers):
            vector[i] = scaler(vector[i])
        return vector

