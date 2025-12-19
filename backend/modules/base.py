"""
Base declarativa para modelos ORM.

Responsabilidades:
- Proveer la clase base común para todos los modelos SQLAlchemy
- Centralizar la configuración declarativa del ORM
"""

# ============================================================================
# IMPORTS
# ============================================================================

from sqlalchemy.orm import DeclarativeBase

# ============================================================================
# BASE ORM
# ============================================================================

class Base(DeclarativeBase):
    """Clase base declarativa para todos los modelos ORM."""
    pass
