"""
Modelo ORM de categorías.

Responsabilidades:
- Representar las categorías principales del sistema
- Servir como referencia para ítems y subcategorías
"""

# ============================================================================
# IMPORTS
# ============================================================================

from sqlalchemy import Column, Integer, String

from modules.base import Base

# ============================================================================
# MODELO CATEGORY
# ============================================================================

class Category(Base):
    """Modelo ORM que representa una categoría principal."""

    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
