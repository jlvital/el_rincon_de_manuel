"""
Aplicación principal del backend.

Responsabilidades:
- Configurar la aplicación FastAPI
- Registrar middlewares y manejadores globales
- Inicializar la base de datos
- Registrar routers de la API
"""

# ============================================================================
# IMPORTS
# ============================================================================

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api import categories as categories_router
from api import items as items_router
from api import subcategories as subcategories_router
from database import init_db
from utils.exception_handlers import domain_error_handler
from utils.exceptions import DomainError

# ============================================================================
# APP PRINCIPAL
# ============================================================================

app = FastAPI(title="El Rincón de Manuel")

# Registrar handler global de errores de dominio
app.add_exception_handler(DomainError, domain_error_handler)

# ============================================================================
# CORS
# ============================================================================

origins = os.getenv("CORS_ORIGINS", "*").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# STARTUP
# ============================================================================

@app.on_event("startup")
async def on_startup() -> None:
    """Inicializar la base de datos al arrancar la aplicación."""
    await init_db()

# ============================================================================
# ROOT
# ============================================================================

@app.get("/api")
async def root() -> dict[str, str]:
    """Endpoint raíz de comprobación del backend."""
    return {"message": "El Rincón de Manuel"}

# ============================================================================
# ROUTERS
# ============================================================================

app.include_router(
    categories_router.router,
    prefix="/api/categories",
    tags=["categories"],
)

app.include_router(
    subcategories_router.router,
    prefix="/api/subcategories",
    tags=["subcategories"],
)

app.include_router(
    items_router.router,
    prefix="/api/items",
    tags=["items"],
)
