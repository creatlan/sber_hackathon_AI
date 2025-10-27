import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List

from backend.app.models import ResponseModel, QueryModel
from backend.app.routes import router

app = FastAPI()
app.include_router(router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=7777)