from io import BytesIO

import openpyxl
from fastapi import UploadFile, File, APIRouter
from starlette.responses import JSONResponse

from backend.app.models import ResponseModel, QueryModel
from backend.model.file_operators.load_from_xlsx import LoadFromExcel
from backend.model.process_item import process_item

backend_routes = APIRouter()


@backend_routes.post("/predict", response_model=ResponseModel)
def predict(query: QueryModel):
    return process_item(query)


@backend_routes.get("/")
def probe():
    return {"ping": "pong"}
