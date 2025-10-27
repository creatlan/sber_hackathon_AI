from typing import List

from pydantic import BaseModel


class QueryModel(BaseModel):
    name: str
    manufacturer: str
    article: str

class ResponseModel(BaseModel):
    analogs: List[str]