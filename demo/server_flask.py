"""
Демонстрационный Flask сервер для подбора аналогов на продукцию конкурентов по описанию и техническим характеристикам
"""
from flask import Flask
from typing import List, Dict
from pydantic import BaseModel
from flask_pydantic import validate
app = Flask(__name__)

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
    'Авт. выкл. NB1-63 1P 16А 6кА х-ка C (DB) (R)': ['EMPTY', '12273DEK', '12502DEK', 'S9F22116'],
    'Автомат 3Р 16А B 6кА ВМ63 КЭАЗ OptiDin': []
}    

@app.post('/predict')
@validate()
def predict(body: QueryModel):
    
    analogs = dummy_data.get(body.name, [])
    return {"analogs": analogs}

@app.get('/')
@validate()
def probe():
    return {"ping": "pong"}

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=9999)