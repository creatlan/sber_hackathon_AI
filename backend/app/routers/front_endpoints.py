from fastapi import UploadFile, File, APIRouter
from starlette.responses import JSONResponse

from backend.app.models import QueryModel
from backend.model.file_operators.load_from_xlsx import LoadFromExcel
from backend.model.init_db import InitDB

frontend_routes = APIRouter(prefix="/frontend", tags=["frontend"])

@frontend_routes.post("/predict")
async def predict(query: QueryModel):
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
    return {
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

@frontend_routes.post("/upload_xlsx")
async def upload(file: UploadFile = File(...)):
    try:
        # Получаем содержимое файла
        contents = await file.read()

        # Создаём объект LoadFromExcel и загружаем файл
        excel_loader = LoadFromExcel(contents)
        excel_loader.load_file()

        # Получаем данные из Excel (например, первые 5 строк)
        context = PostCommunicationalSystem()
        db = InitDB().add(excel_loader, context)
        return context.id()

    except Exception as e:
        return JSONResponse(status_code=400, content={"message": f"Error: {str(e)}"})


@frontend_routes.post("/xlsx_status/{communicational_id}")
async def xlsx_status(communicational_id: str):
    """
        "data": {...}
    200:

    """
    if False:
        # new schema found
        return {
            "field1": "type: int | str | float | ...",
            "field2": "type: int | str | float | ..."
        }
    elif False:
        pass


@frontend_routes.post("/xlsx_status/update_properties/{communicational_id}")
async def xlsx_status(communicational_id: str, shema_properties: dict):
    """
    shema_properties: dict
    {
        "field1": [">", "="] | ["<", "="] | ["<"] | ...,
        "field2": [">", "="] | ["<", "="] | ["<"] | ...,
        "field3": [">", "="] | ["<", "="] | ["<"] | ...
        ...
    }
    """
    pass


class PostCommunicationalSystem:
    def raise_event(self):
        pass
