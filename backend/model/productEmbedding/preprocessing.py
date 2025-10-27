from typing import Callable

import numpy as np

from backend.model.globals import MetaDatedIndex
from backend.model.schemas import CategorySchemaIO

def simple_representation(data) -> int:
    if isinstance(data, str):
        return sum(256 ** (len(data) - i) * ord(ch) for i, ch in enumerate(data)) % 2**32
    return int(data) if data is not None else 0


def vectorize(data: dict[str, any]) -> np.ndarray[int]:
    schema = CategorySchemaIO.get_data()[data["category"]]
    result = np.ndarray(len(schema.keys() - set(MetaDatedIndex.dropping_cols)), dtype=int)
    for i, column in enumerate(schema.keys() - set(MetaDatedIndex.dropping_cols)):
        if column not in data:
            result[i] = 0
            continue
        result[i] = simple_representation(data[column])
    # todo normalize vector
    return result.reshape(1, -1)

class Encoder:
    def __init__(self, category: str, scalers: list[Callable[[float], float]]):
        self.schema = CategorySchemaIO.get_data()[category]
        self.scalers = scalers

    def encode(self, data: dict[str, any]):
        vector = vectorize(data)
        for i, scaler in enumerate(self.scalers):
            vector[i] = scaler(vector[i])
        return vector

