from backend.app.main import app
from backend.app.models import ResponseModel, QueryModel
from backend.model.process_item import process_item


@app.post("/predict", response_model=ResponseModel)
def predict(query: QueryModel):
    return process_item(query)


@app.get("/")
def probe():
    return {"ping": "pong"}
