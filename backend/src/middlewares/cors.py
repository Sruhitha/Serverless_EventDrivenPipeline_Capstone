from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import config

origins = [
    origin.strip()
    for origin in config.get("CORS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
    if origin.strip()
]


def apply_cors_middleware(app: FastAPI):
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    return app