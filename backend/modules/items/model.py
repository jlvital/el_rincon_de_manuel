"""
Modelos ORM de ítems.

Responsabilidades:
- Definir la estructura de los ítems del inventario
- Declarar enums de dominio usados por la base de datos
- Representar información específica de ropa (talla y temporada)
"""

# ============================================================================
# IMPORTS
# ============================================================================

import enum

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, func
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import relationship

from modules.base import Base

# ============================================================================
# ENUMS DE DOMINIO (PYTHON)
# ============================================================================

class ItemTypeEnum(str, enum.Enum):
    """Tipos de origen de un ítem."""

    COMPRADO = "Comprado"
    PRESTADO = "Prestado"
    REGALADO = "Regalado"


class SeasonEnum(str, enum.Enum):
    """Temporadas para ropa."""

    PRIMAVERA = "Primavera"
    VERANO = "Verano"
    OTONO = "Otoño"
    INVIERNO = "Invierno"


class SizeEnum(str, enum.Enum):
    """Intervalos de tallas definidos."""

    PRIMERA_PUESTA = "Primera puesta (0-1 mes)"
    M1_M3 = "1-3 meses"
    M3_M6 = "3-6 meses"
    M6_M9 = "6-9 meses"
    M9_M12 = "9-12 meses"
    M12_M18 = "12-18 meses"
    M18_M24 = "18-24 meses"
    MAS_M24 = "Más de 24 meses"

# ============================================================================
# ITEM
# ============================================================================

class Item(Base):
    """Modelo ORM que representa un ítem del inventario."""

    __tablename__ = "items"

    id = Column(Integer, primary_key=True)

    category_id = Column(
        Integer,
        ForeignKey("categories.id"),
        nullable=False,
    )
    subcategory_id = Column(
        Integer,
        ForeignKey("subcategories.id"),
        nullable=False,
    )

    item_type = Column(
        SQLEnum(ItemTypeEnum, name="itemtypeenum", create_type=False),
        nullable=False,
    )

    brand = Column(String(100))
    color = Column(String(50))
    person = Column(String(100))  # Quién prestó o regaló el ítem
    notes = Column(String(1000))  # Observaciones del ítem
    image_url = Column(String, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    # Relaciones
    clothes_info = relationship(
        "ClothesInfo",
        uselist=False,
        back_populates="item",
        cascade="all, delete-orphan",
    )
    subcategory = relationship(
        "Subcategory",
        back_populates="items",
    )

# ============================================================================
# MODELO CLOTHES_INFO
# ============================================================================

class ClothesInfo(Base):
    """Modelo ORM con información específica de ropa."""

    __tablename__ = "clothes_info"

    id = Column(Integer, primary_key=True)

    item_id = Column(
        Integer,
        ForeignKey("items.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )

    size = Column(
        SQLEnum(SizeEnum, name="size_enum", create_type=False),
        nullable=False,
    )
    season = Column(
        SQLEnum(SeasonEnum, name="season_enum", create_type=False),
        nullable=False,
    )

    # Relaciones
    item = relationship(
        "Item",
        back_populates="clothes_info",
    )
