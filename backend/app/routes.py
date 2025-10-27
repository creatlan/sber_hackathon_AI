from io import BytesIO

import openpyxl
from fastapi import UploadFile, File, APIRouter
from starlette.responses import JSONResponse

from backend.app.models import ResponseModel, QueryModel
from backend.model.file_operators.load_from_xlsx import LoadFromExcel
from backend.model.process_item import process_item

router = APIRouter()


@router.post("/predict", response_model=ResponseModel)
def predict(query: QueryModel):
    return ResponseModel(analogs=["C9D65640", "16351DEK", "S9D56640"])


@router.post("/upload_xlsx/")
async def upload_xlsx(file: UploadFile = File(...)):
    try:
        # Получаем содержимое файла
        contents = await file.read()

        # Создаём объект LoadFromExcel и загружаем файл
        excel_loader = LoadFromExcel(contents)
        excel_loader.load_file()

        # Получаем данные из Excel (например, первые 5 строк)
        rows = excel_loader.get_rows()

        return {"message": "File uploaded successfully", "data": rows}

    except Exception as e:
        return JSONResponse(status_code=400, content={"message": f"Error: {str(e)}"})


@router.get("/")
def probe():
    return {"ping": "pong"}
