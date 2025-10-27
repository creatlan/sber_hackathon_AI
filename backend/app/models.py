from typing import List, Dict, Any

from pydantic import BaseModel


class QueryModel(BaseModel):
    name: str
    manufacturer: str
    article: str


class ResponseModel(BaseModel):
    # analogs — список объектов с произвольными полями (ключи — строки, значения — любые)
    analogs: List[Dict[str, Any]]