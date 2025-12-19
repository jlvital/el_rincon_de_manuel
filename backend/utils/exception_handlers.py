"""
Manejadores de excepciones de dominio.

Responsabilidades:
- Traducir excepciones de dominio a respuestas HTTP
- Centralizar el manejo de errores de negocio en la capa API
"""

# ============================================================================
# IMPORTS
# ============================================================================

from fastapi import Request
from fastapi.responses import JSONResponse

from utils.exceptions import DomainError

# ============================================================================
# MANEJADOR DE EXCEPCIONES
# ============================================================================

async def domain_error_handler(
    request: Request,
    exc: DomainError,
) -> JSONResponse:
    """Convertir un DomainError en una respuesta HTTP JSON."""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.message},
    )
