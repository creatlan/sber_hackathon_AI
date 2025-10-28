from fastapi import APIRouter
from backend.app.models import QueryModel

frontend_routes = APIRouter(prefix="/frontend", tags=["frontend"])


@frontend_routes.post("/predict")
async def predict(query: QueryModel):
    # Minimal stub: backend will implement real prediction
    return {"analogs": []}


@frontend_routes.get("/search/{article}")
async def search(article: str):
    # Minimal stub returning a single object when full match
    return {
        "Артикул": "SE-C9-006",
        "Наименование": "Автоматический выключатель City9 Set 1 полюс",
        "Производитель": "Systeme Electric",
        "Линейка": "City9 Set",
        "Количество полюсов": 1,
        "Номинальный ток (А)": 10,
        "Отключающая способность (кА)": 4.5,
        "Тип кривой": "C",
        "Количество модулей (9мм)": 1,
    }


@frontend_routes.post("/upload_xlsx")
async def upload_stub():
    # Frontend should call root /upload_xlsx/ but we keep a small stub here as well
    return {"task_id": "frontend-stub", "status": "queued"}


@frontend_routes.get("/xlsx_status/{communicational_id}")
async def xlsx_status_stub(communicational_id: str):
    # Minimal stub response: no new categories found by default
    return {
        "task_id": communicational_id, "status": "completed", "progress": 100,
        "result": {"new_categories": {
            "Кол-во полюсов": "str",
            "Ном. ток, А": "int",
            "Откл. способность, кА": "float",
            "Тип кривой": "str",
            "Чувствительность, мА": "int",
            "Тип ВДТ": "str",
            "Селективный ВДТ": "bool",
            "Ном. рабочее напряжение расцепителя, В пер. ток": "int",
            "Ном. ток AC-7a, А": "int",
            "Ном. ток AC-7b, А": "int",
            "Тип контактов": "str",
            "Цвет/тип индикатора": "str",
            "Класс ОПН": "str",
            "Максимальное рабочее напряжение Uc, В": "int",
            "Максимальный разрядный ток Imax, кА": "float",
            "Кол-во модулей (кратно 9 мм)": "int",
            "Вольтаж, В": "int",
            "Артикул (Аналог)": "str",
            "Наименование": "str",
            "Класс": "str"
        }
        }
    }


@frontend_routes.post("/xlsx_status/update_properties/{communicational_id}")
async def xlsx_status_update_stub(communicational_id: str, shema_properties: dict):
    # Accept admin selections (stub) — backend will persist later
    """
    {
        "task_id": "41f9e0d2-6180-40b0-be6a-68ccad05343b",
        "accepted_categories": [
        {
        "category_id": "lampochki-001",
        "category_name": "Лампочки",
        "fields": [
        { "name": "МОЩНОСТЬ", "type": "numeric", "rule": "equal" },
        { "name": "цвет", "type": "categorical", "rule": "important" },
        { "name": "цоколь", "type": "categorical", "rule": "important" }
        ]
        },
        {
        "category_id": "cable-002",
        "category_name": "Кабели",
        "fields": [
        { "name": "длина", "type": "numeric", "rule": "greater_or_equal" },
        { "name": "сечение", "type": "numeric", "rule": "ignore" },
        { "name": "цвет_изоляции", "type": "categorical", "rule": "ignore" }
        ]
        }
        ]
    }
    """
    return {"ok": True, "saved": True}
