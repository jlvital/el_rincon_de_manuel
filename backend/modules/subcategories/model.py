"""
Modelos ORM de subcategorías.

Responsabilidades:
- Representar subcategorías del inventario
- Mantener el contador sincronizado de ítems por subcategoría
"""

# ============================================================================
# IMPORTS
# ============================================================================

from sqlalchemy import Boolean, Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from modules.base import Base

# ============================================================================
# MODELO SUBCATEGORY
# ============================================================================

class Subcategory(Base):
    """Modelo ORM que representa una subcategoría del inventario."""

    __tablename__ = "subcategories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)
    is_custom = Column(Boolean, default=False)
    icon_url = Column(String, nullable=True)

    # Relaciones
    category = relationship(
        "Category",
        backref="subcategories",
    )
    items = relationship(
        "Item",
        back_populates="subcategory",
    )
    counts = relationship(
        "SubcategoryCount",
        backref="subcategory",
        uselist=False,
    )

# ============================================================================
# MODELO SUBCATEGORY_COUNT
# ============================================================================

class SubcategoryCount(Base):
    """Modelo ORM que mantiene el contador de ítems por subcategoría."""

    __tablename__ = "subcategory_counts"

    subcategory_id = Column(
        Integer,
        ForeignKey("subcategories.id"),
        primary_key=True,
    )
    count = Column(Integer, default=0)
