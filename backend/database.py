"""
Configuración y gestión de la base de datos.

Responsabilidades:
- Cargar la configuración de conexión desde variables de entorno
- Crear el motor y la sesión asíncrona de SQLAlchemy
- Proveer dependencias de base de datos para FastAPI
"""

# ============================================================================
# IMPORTS
# ============================================================================

import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from modules.base import Base

# ============================================================================
# CONFIGURACIÓN DE ENTORNO
# ============================================================================

env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)

# ============================================================================
# CONFIGURACIÓN DE BASE DE DATOS
# ============================================================================

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    # La URL de conexión es obligatoria para iniciar el backend
    raise ValueError("La variable de entorno DATABASE_URL no está definida en .env")

# ============================================================================
# MOTOR Y SESIÓN ASÍNCRONA
# ============================================================================

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    future=True,
)

SessionLocal = async_sessionmaker(
    engine,
    expire_on_commit=False,
    class_=AsyncSession,
)

# ============================================================================
# INICIALIZACIÓN DE LA BASE DE DATOS
# ============================================================================

async def init_db() -> None:
    """Inicializar todas las tablas definidas en los modelos."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# ============================================================================
# DEPENDENCIA PARA FASTAPI
# ============================================================================

async def get_db() -> AsyncSession:
    """Proveer una sesión de base de datos para rutas FastAPI."""
    async with SessionLocal() as session:
        yield session
