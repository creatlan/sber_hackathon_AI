"""
Демонстрационный FastAPI сервер для подбора аналогов на продукцию конкурентов по описанию и техническим характеристикам
"""
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List

app = FastAPI()

class QueryModel(BaseModel):
    name: str
    manufacturer: str
    article: str

class ResponseModel(BaseModel):
    analogs: List[str]

dummy_data = {
    'KARAT АВДТ 32 B16 10мА тип A IEK': ['C9D61616', '16338DEK', 'S9D55616'],
    'KARAT АВДТ 32 C10 30мА тип A IEK': ['C9D65610', '16346DEK', 'S9D56610'],
    'KARAT АВДТ 34 C16 30мА тип A IEK': [],
    'KARAT Авт. выкл. ВА47-100 1P C 10А 10кА IEK': ['13152DEK', 'S9F32110'],
    'KARAT Авт. выкл. ВА47-60M 2P C 63А 6кА IEK': ['C9F36263', '12295DEK', '12517DEK', 'S9F22263', '12522DEK', 'S9F22325'],
    'KARAT Авт. выкл. ВА47-60M 3P C 25А 6кА IEK': ['C9F36325', '12307DEK'],
    'Авт. выкл. NB1-63 1P 10А 6кА х-ка C (DB) (R)': ['C9F36110', '12271DEK', '12501DEK', 'S9F22110'],
    'Авт. выкл. NB1-63 1P 13А 6кА х-ка C (DB) (R)': ['12272DEK', 'S9F22113'],
    'Авт. выкл. NB1-63 1P 16А 6кА х-ка C (DB) (R)': ['C9F36116', '12273DEK', '12502DEK', 'S9F22116'],
    'Автомат 3Р 16А B 6кА ВМ63 КЭАЗ OptiDin': ['C9F16316', '12241DEK', 'S9F21316']
}

@app.post("/predict", response_model=ResponseModel)
def predict(query: QueryModel):
    analogs = dummy_data.get(query.name, [])
    return {"analogs": analogs}

@app.get("/")
def probe():
    return {"ping": "pong"}


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=7777)