import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List

from backend.app.models import ResponseModel, QueryModel
from backend.app.routers import frontend_routes, backend_routes
from backend.model.init_db import InitDB
from backend.app.routers import frontend_routes

app = FastAPI()

# Enable CORS for development: allow frontend on localhost (adjust in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routes so endpoint decorators run and register on `app`
app.include_router(frontend_routes)
app.include_router(backend_routes)


if __name__ == "__main__":
    print("Initializing database...")
    InitDB().init_db()
    print("Starting server...")
    uvicorn.run(app, host="0.0.0.0", port=7777)
