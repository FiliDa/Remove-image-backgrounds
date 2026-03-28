from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from sqlalchemy import create_engine
from .db import engine
from .models_sa import Base
from .routers.photo import router as photo_router
from .admin import setup_admin
from .ui import router as ui_router

app = FastAPI(
    title="Remover API",
    version="1.0.0",
    description="API для удаления фона с изображений с проксированием на внешний Core API. Включает админ-панель и UI-тестер.",
    contact={"name": "Remover", "email": "admin@example.com"},
)

Base.metadata.create_all(engine)
setup_admin(app)
app.include_router(photo_router)
app.include_router(ui_router)
_static_dir = Path(__file__).resolve().parent.parent / "static"
_static_dir.mkdir(parents=True, exist_ok=True)
(_static_dir / "results").mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory=str(_static_dir)), name="static")
