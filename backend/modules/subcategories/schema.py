"""
Esquemas Pydantic para subcategorías.

Responsabilidades:
- Definir esquemas de creación y actualización de subcategorías
- Exponer DTOs de salida con contadores asociados
- Servir de contrato entre la API y el dominio de subcategorías
"""

# ============================================================================
# IMPORTS
# ============================================================================

from pydantic import BaseModel, Field

# ============================================================================
# SUBCATEGORY — CREACIÓN
# ============================================================================

class SubcategoryCreate(BaseModel):
    """Esquema de creación de subcategoría."""

    name: str = Field(..., min_length=1, max_length=100)
    category_id: int = Field(..., ge=1)
    icon_url: str | None = None  # URL del icono (gestionado vía Cloudinary)

# ============================================================================
# SUBCATEGORY — ACTUALIZACIÓN
# ============================================================================

class SubcategoryUpdate(BaseModel):
    """Esquema de actualización parcial de subcategoría (PATCH)."""

    name: str | None = Field(None, min_length=1, max_length=100)
    category_id: int | None = Field(None, ge=1)
    icon_url: str | None = None

# ============================================================================
# SUBCATEGORY — SALIDA (DETALLE)
# ============================================================================

class SubcategoryOut(BaseModel):
    """
    Esquema de salida de subcategoría con contador.

    DTO compuesto:
    - datos de la subcategoría
    - contador de ítems asociados
    """

    id: int
    name: str
    category_id: int
    is_custom: bool
    count: int
    icon_url: str | None = None

    model_config = {"from_attributes": True}

# ============================================================================
# SUBCATEGORY — SALIDA (LISTADO / GRID)
# ============================================================================

class SubcategoryListOut(BaseModel):
    """Esquema reducido para listados y grids de subcategorías."""

    id: int
    name: str
    count: int
    icon_url: str | None = None

    model_config = {"from_attributes": True}
