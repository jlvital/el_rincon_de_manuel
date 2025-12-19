"""
Esquemas Pydantic para ítems.

Responsabilidades:
- Definir esquemas de entrada y salida de ítems
- Validar estructura de datos en creación y actualización
- Servir de contrato entre API y dominio
"""

# ============================================================================
# IMPORTS
# ============================================================================

from datetime import datetime
from typing import List

from pydantic import BaseModel, model_validator

from modules.clothes.schema import (
    ClothesInfoCreate,
    ClothesInfoOut,
    ClothesInfoUpdate,
)
from modules.items.model import ItemTypeEnum, SeasonEnum, SizeEnum

# ============================================================================
# ITEM — CREACIÓN
# ============================================================================

class ItemCreate(BaseModel):
    """Esquema de creación de ítems (POST)."""

    category_id: int
    subcategory_id: int | None = None
    subcategory_name: str | None = None

    brand: str | None = None
    color: str | None = None
    item_type: ItemTypeEnum
    person: str | None = None
    notes: str | None = None

    clothes_info: ClothesInfoCreate | None = None

    @model_validator(mode="after")
    def validate_create(self):
        """Validar coherencia estructural del payload de creación."""
        # Subcategoría: id o nombre (obligatorio, pero no ambos)
        if not self.subcategory_id and not self.subcategory_name:
            raise ValueError("Debe indicarse subcategory_id o subcategory_name")

        if self.subcategory_id and self.subcategory_name:
            raise ValueError("Indique solo subcategory_id o subcategory_name, no ambos")

        # Validación estructural de clothes_info
        if self.clothes_info is not None:
            if not self.clothes_info.size or not self.clothes_info.season:
                raise ValueError("clothes_info debe incluir talla y temporada")

        return self

# ============================================================================
# ITEM — ACTUALIZACIÓN
# ============================================================================

class ItemUpdate(BaseModel):
    """Esquema de actualización parcial de ítems (PATCH)."""

    category_id: int | None = None
    subcategory_id: int | None = None
    subcategory_name: str | None = None

    brand: str | None = None
    color: str | None = None
    item_type: ItemTypeEnum | None = None
    person: str | None = None
    notes: str | None = None

    clothes_info: ClothesInfoUpdate | None = None

    @model_validator(mode="after")
    def validate_update(self):
        """Validar coherencia estructural del payload de actualización."""
        # No permitir id y nombre de subcategoría a la vez
        if self.subcategory_id and self.subcategory_name:
            raise ValueError("Indique solo subcategory_id o subcategory_name, no ambos")

        return self

# ============================================================================
# ITEM — SALIDA
# ============================================================================

class ItemOut(BaseModel):
    """Esquema de salida de ítems."""

    id: int
    category_id: int
    subcategory_id: int

    brand: str | None
    color: str | None
    item_type: ItemTypeEnum
    person: str | None
    notes: str | None
    image_url: str | None

    created_at: datetime
    updated_at: datetime | None

    clothes_info: ClothesInfoOut | None = None

    model_config = {"from_attributes": True}

# ============================================================================
# ESQUEMAS DE AGREGACIÓN (USO FUTURO)
# ============================================================================

class SeasonSubcategoryCount(BaseModel):
    subcategory_id: int
    subcategory_name: str
    count: int

    model_config = {"from_attributes": True}


class SeasonAggregation(BaseModel):
    season: SeasonEnum
    total: int
    subcategories: List[SeasonSubcategoryCount]

    model_config = {"from_attributes": True}


class SizeSubcategoryCount(BaseModel):
    subcategory_id: int
    subcategory_name: str
    count: int

    model_config = {"from_attributes": True}


class SizeAggregation(BaseModel):
    size: SizeEnum
    total: int
    subcategories: List[SizeSubcategoryCount]

    model_config = {"from_attributes": True}


class ColorSubcategoryCount(BaseModel):
    subcategory_id: int
    subcategory_name: str
    count: int

    model_config = {"from_attributes": True}


class ColorAggregation(BaseModel):
    color: str
    total: int
    subcategories: List[ColorSubcategoryCount]

    model_config = {"from_attributes": True}


class TypeSubcategoryCount(BaseModel):
    subcategory_id: int
    subcategory_name: str
    count: int

    model_config = {"from_attributes": True}


class TypeAggregation(BaseModel):
    item_type: ItemTypeEnum
    total: int
    subcategories: List[TypeSubcategoryCount]

    model_config = {"from_attributes": True}
