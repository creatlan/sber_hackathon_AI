from fastapi import APIRouter, HTTPException, UploadFile, File
from backend.app.models import QueryModel
import uuid

from backend.bd import CollectionSDK

frontend_routes = APIRouter(prefix="/frontend", tags=["frontend"])

# In-memory TASKS store for frontend-facing endpoints (demo/testing)
TASKS = {}

@frontend_routes.delete("/delete/{article}")
async def delete_article(article: str):
    return CollectionSDK().delete_switch(article)

@frontend_routes.post("/predict")
async def predict(query: QueryModel):
    # Minimal stub: backend will implement real prediction
    return {"analogs": [
        {
            "Артикул": "SE-C9-001",
            "Наименование": "Щиток распределительный City9 Set 12 модулей",
            "Производитель": "Systeme Electric",
            "Линейка": "City9 Set",
            "Количество полюсов": 1,
            "Номинальный ток (А)": 16,
            "Отключающая способность (кА)": 4.5,
            "Тип кривой": "C",
            "Количество модулей (9мм)": 12
        },
        {
            "Артикул": "SE-C9-002",
            "Наименование": "Автоматический выключатель City9 Set 2 полюса",
            "Производитель": "Systeme Electric",
            "Линейка": "City9 Set",
            "Количество полюсов": 2,
            "Номинальный ток (А)": 25,
            "Отключающая способность (кА)": 6,
            "Тип кривой": "B",
            "Количество модулей (9мм)": 2
        },
        {
            "Артикул": "SE-C9-003",
            "Наименование": "Провод медный ВВГ-П 3x2.5",
            "Производитель": "Systeme Electric",
            "Линейка": "City9 Set",
            "Количество полюсов": 0,
            "Номинальный ток (А)": 20,
            "Отключающая способность (кА)": "null",
            "Тип кривой": "null",
            "Количество модулей (9мм)": 0
        },
        {
            "Артикул": "SE-C9-004",
            "Наименование": "УЗО City9 Set 4 полюса",
            "Производитель": "Systeme Electric",
            "Линейка": "City9 Set",
            "Количество полюсов": 4,
            "Номинальный ток (А)": 40,
            "Отключающая способность (кА)": 6,
            "Тип кривой": "AC",
            "Количество модулей (9мм)": 4
        },
        {
            "Артикул": "SE-C9-005",
            "Наименование": "Щиток навесной City9 Set 24 модуля",
            "Производитель": "Systeme Electric",
            "Линейка": "City9 Set",
            "Количество полюсов": 1,
            "Номинальный ток (А)": 16,
            "Отключающая способность (кА)": 4.5,
            "Тип кривой": "C",
            "Количество модулей (9мм)": 24
        },
        {
            "Артикул": "SE-C9-006",
            "Наименование": "Автоматический выключатель City9 Set 1 полюс",
            "Производитель": "Systeme Electric",
            "Линейка": "City9 Set",
            "Количество полюсов": 1,
            "Номинальный ток (А)": 10,
            "Отключающая способность (кА)": 4.5,
            "Тип кривой": "C",
            "Количество модулей (9мм)": 1
        }
    ]}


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
    # Simple stub for frontend that returns a task id.
    # Note: the frontend actually posts a multipart file to /frontend/upload_xlsx/;
    # we also provide a file-accepting variant below.
    task_id = str(uuid.uuid4())
    TASKS[task_id] = {"status": "queued", "progress": 0, "result": None}
    return {"task_id": task_id, "status": "queued"}


@frontend_routes.post("/upload_xlsx/")
async def upload_xlsx_file(file: UploadFile = File(...)):
    # Accept the uploaded file and create a demo task that needs review
    try:
        await file.read()
        task_id = str(uuid.uuid4())
        TASKS[task_id] = {"status": "queued", "progress": 0, "result": None}

        # Immediately simulate detection of a new category for demo
        TASKS[task_id]["status"] = "needs_review"
        TASKS[task_id]["progress"] = 100
        TASKS[task_id]["result"] = {
            "new_categories": [
                {
                    "category_id": "lamp-temp-1",
                    "category_name": "Лампочки",
                    "fields": [
                        {"name": "мощность", "type": "numeric", "example_values": [5, 7.5, 10]},
                        {"name": "цвет", "type": "categorical", "example_values": ["тёплый", "холодный"]},
                        {"name": "цоколь", "type": "categorical", "example_values": ["E27", "GU10"]}
                    ]
                },
                {
                    "category_id": "lamp-temp-2",
                    "category_name": "Лампочки - группа 2",
                    "fields": [
                        {"name": "мощность", "type": "numeric", "example_values": [12, 15]},
                        {"name": "цвет", "type": "categorical", "example_values": ["нейтральный", "холодный"]}
                    ]
                }
            ]
        }

        print(f"[upload_xlsx] created task {task_id}")
        return {"task_id": task_id, "status": "queued"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@frontend_routes.get("/xlsx_status/{communicational_id}")
async def xlsx_status_stub(communicational_id: str):
    # Minimal stub response: no new categories found by default
    return {
        "task_id": communicational_id, "status": "needs_review", "progress": 100,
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
        }}
    }


@frontend_routes.get("/debug/tasks/{task_id}")
async def debug_task(task_id: str):
    # debug helper to inspect TASKS content
    task = TASKS.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="task not found")
    return {"task_id": task_id, "task": task}



@frontend_routes.post("/xlsx_status/update_properties/{communicational_id}")
async def xlsx_status_update_stub(communicational_id: str, shema_properties: dict):
    # Accept admin selections and persist them into in-memory TASKS for demo.
    task = TASKS.get(communicational_id)
    if not task:
        raise HTTPException(status_code=404, detail="task not found")

    # store accepted categories under result.accepted_categories
    try:
        if task.get("result") is None:
            task["result"] = {}
        # expected payload contains accepted_categories array
        accepted = shema_properties.get("accepted_categories") or shema_properties.get("accepted_categories", [])
        # write into task result
        task["result"]["accepted_categories"] = accepted
        # mark task as completed after admin review
        task["status"] = "completed"
        task["progress"] = 100
        return {"ok": True, "saved": True, "accepted_categories": accepted}
    except Exception:
        raise HTTPException(status_code=500, detail="failed to save properties")