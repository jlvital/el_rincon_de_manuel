"""
Esquemas Pydantic para categorías.

Responsabilidades:
- Definir esquemas de salida de categorías
- Servir de contrato para endpoints de solo lectura
"""

# ============================================================================
# IMPORTS
# ============================================================================

from pydantic import BaseModel, Field

# ============================================================================
# SCHEMAS
# ============================================================================

class CategoryOut(BaseModel):
    """Esquema de salida para categorías."""

    id: int
    name: str

    model_config = {"from_attributes": True}


class CategoryCreate(BaseModel):
    """Esquema de creación de categoría."""

    name: str = Field(..., min_length=1, max_length=50)


class CategoryUpdate(BaseModel):
    """Esquema de actualización de categoría."""

    name: str | None = Field(None, min_length=1, max_length=50)
