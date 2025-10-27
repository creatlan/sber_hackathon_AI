from datetime import datetime

from backend.app.models import QueryModel, ResponseModel
from backend.model.gigachat_io.gigachat_io import GigaChat
from backend.model.retrival import get_neighbours
from backend.model.schemas import CategorySchemaIO

dummy_data = {
    'KARAT АВДТ 32 B16 10мА тип A IEK': ['C9D61616', '16338DEK', 'S9D55616'],
    'KARAT АВДТ 32 C10 30мА тип A IEK': ['C9D65610', '16346DEK', 'S9D56610'],
    'KARAT АВДТ 34 C16 30мА тип A IEK': [],
    'KARAT Авт. выкл. ВА47-100 1P C 10А 10кА IEK': ['13152DEK', 'S9F32110'],
    'KARAT Авт. выкл. ВА47-60M 2P C 63А 6кА IEK': ['C9F36263', '12295DEK', '12517DEK', 'S9F22263', '12522DEK',
                                                   'S9F22325'],
    'KARAT Авт. выкл. ВА47-60M 3P C 25А 6кА IEK': ['C9F36325', '12307DEK'],
    'Авт. выкл. NB1-63 1P 10А 6кА х-ка C (DB) (R)': ['C9F36110', '12271DEK', '12501DEK', 'S9F22110'],
    'Авт. выкл. NB1-63 1P 13А 6кА х-ка C (DB) (R)': ['12272DEK', 'S9F22113'],
    'Авт. выкл. NB1-63 1P 16А 6кА х-ка C (DB) (R)': ['C9F36116', '12273DEK', '12502DEK', 'S9F22116'],
    'Автомат 3Р 16А B 6кА ВМ63 КЭАЗ OptiDin': ['C9F16316', '12241DEK', 'S9F21316']
}




def process_item(query: QueryModel) -> ResponseModel:
    gigachat = GigaChat()
    category_schema = CategorySchemaIO()
    # get all categories
    categories = category_schema.get_data().keys()
    # choose category
    is_new, category = gigachat.get_category(list(categories), str(query))
    if is_new:
        return ResponseModel(analogs=[])
    else:
        schema = category_schema.get_data()[category]

    filled_schema = gigachat.fill_schema(schema, str(query))
    filled_schema["category"] = category

    neighbours = get_neighbours(filled_schema, k=15)

    best_neighbours : list = gigachat.choose_most_relevant(filled_schema, neighbours)
    return ResponseModel(analogs=best_neighbours)



"""
Ток - одинаковый
Фаза - 1-3 полюсные, обязательно совпадают, УЗО = 2
Характеристика ПЦД - скорость подключения
Стойкость может быть больше
"""

def hardcoded(query, neighbours):
    pass