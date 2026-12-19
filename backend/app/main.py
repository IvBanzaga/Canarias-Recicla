import json
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

BACKEND_DIR = Path(__file__).resolve().parents[1]
CATALOG_PATH = Path(__file__).resolve().parent / "data" / "residuos.json"

load_dotenv(BACKEND_DIR / ".env")


def load_catalog() -> dict[str, Any]:
    try:
        catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    except OSError as error:
        raise RuntimeError(f"No se pudo leer el catálogo: {CATALOG_PATH}") from error
    except json.JSONDecodeError as error:
        raise RuntimeError(f"El catálogo no contiene JSON válido: {CATALOG_PATH}") from error

    if not isinstance(catalog, dict) or not isinstance(catalog.get("items"), list):
        raise RuntimeError("El catálogo debe ser un objeto JSON con una lista 'items'.")

    return catalog


catalog = load_catalog()
allowed_origins = [
    origin.strip()
    for origin in os.getenv(
        "FRONTEND_ORIGINS",
        "http://localhost:5173",
    ).split(",")
    if origin.strip()
]

if not allowed_origins:
    raise RuntimeError("FRONTEND_ORIGINS debe incluir al menos un origen.")

app = FastAPI(title="Recicla Canarias API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["Accept"],
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/catalog")
def get_catalog() -> dict[str, Any]:
    return catalog
