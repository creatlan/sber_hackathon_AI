from fastapi import APIRouter, UploadFile, File
from starlette.responses import JSONResponse

from backend.app.models import ResponseModel, QueryModel

router = APIRouter()

# Minimal in-memory task store for demo/testing. Backend team should replace with DB/queue.
TASKS = {}



@router.post("/predict", response_model=ResponseModel)
def predict(query: QueryModel):
    # return process_item(query)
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


@router.post("/upload_xlsx/")
async def upload_xlsx(file: UploadFile = File(...)):
    try:
        # Read file to consume input (but do not process here)
        _ = await file.read()

        # Create a very small stubbed task entry. Backend should replace with real tasking.
        import uuid

        task_id = str(uuid.uuid4())
        TASKS[task_id] = {"status": "queued", "progress": 0, "result": None}

        # For testing: simulate detection of a new category so frontend shows review UI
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
                    ],
                    "sample_products": [
                        {"Артикул": "LMP-001", "Наименование": "Лампочка A", "мощность": 5, "цвет": "тёплый", "цоколь": "E27"},
                        {"Артикул": "LMP-002", "Наименование": "Лампочка B", "мощность": 7.5, "цвет": "холодный", "цоколь": "GU10"}
                    ]
                }
            ]
        }

        return {"task_id": task_id, "status": "queued"}

    except Exception as e:
        return JSONResponse(status_code=400, content={"message": f"Error: {str(e)}"})


@router.get("/xlsx_status/{task_id}")
def xlsx_status(task_id: str):
    task = TASKS.get(task_id)
    if not task:
        return JSONResponse(status_code=404, content={"message": "task not found"})
    return {"task_id": task_id, "status": task["status"], "progress": task.get("progress", 0), "result": task.get("result")}


@router.get("/")
def probe():
    return {"ping": "pong"}
