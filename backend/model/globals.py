from pathlib import Path

import faiss
import json

schemas = json.load(open(Path(__file__).parent / "schemas" / "category_schemas.json", encoding="utf-8"))


exel_columns = 20
exel_head = ["Производитель", "Линейка", "Кол-во полюсов", "Ном. ток, А", "Откл. способность, кА", "Тип кривой",
             "Чувствительность, мА", "Тип ВДТ", "Селективный ВДТ", "Ном. рабочее напряжение расцепителя, В пер. ток",
             "Ном. ток AC-7a, А", "Ном. ток AC-7b, А", "Тип контактов",	"Цвет/тип индикатора", "Класс ОПН",
             "Максимальное рабочее напряжение Uc, В", "Максимальный разрядный ток Imax, кА",
             "Кол-во модулей (кратно 9 мм)", "Артикул (Аналог)", "Наименование"]
head_idx = {col:idx for idx, col in enumerate(exel_head)}

class MetaDatedIndex(faiss.IndexFlatL2):
    dropping_cols = ("Наименование", "category", "Артикул", "Линейка")
    def __init__(self, *args) -> None:
        super().__init__(*args)
        self.meta = []

db_imitation: dict[str, MetaDatedIndex] = {}