"""
Esquemas Pydantic para información específica de ropa.

Responsabilidades:
- Definir esquemas de entrada y salida para talla y temporada
- Servir de soporte a ítems cuya categoría es Ropa
"""

# ============================================================================
# IMPORTS
# ============================================================================

from pydantic import BaseModel

from modules.items.model import SeasonEnum, SizeEnum

# ============================================================================
# SCHEMAS
# ============================================================================

class ClothesInfoCreate(BaseModel):
    """Esquema de creación de información de ropa."""

    size: SizeEnum
    season: SeasonEnum


class ClothesInfoUpdate(BaseModel):
    """Esquema de actualización parcial de información de ropa."""

    size: SizeEnum | None = None
    season: SeasonEnum | None = None


class ClothesInfoOut(BaseModel):
    """Esquema de salida de información de ropa."""

    id: int
    size: SizeEnum
    season: SeasonEnum

    model_config = {"from_attributes": True}
