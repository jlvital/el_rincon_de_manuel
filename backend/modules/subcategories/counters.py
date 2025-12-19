"""
Gestión de contadores de subcategorías.

Responsabilidades:
- Mantener sincronizado el número de ítems por subcategoría
- Garantizar consistencia transaccional de los contadores
- Detectar estados inválidos de datos
"""

# ============================================================================
# IMPORTS
# ============================================================================

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from modules.subcategories.model import SubcategoryCount
from utils.exceptions import DomainError

# ============================================================================
# INCREMENTO DE CONTADOR
# ============================================================================

async def increment_subcategory_count(
    db: AsyncSession,
    subcategory_id: int,
) -> None:
    """Incrementa el contador de una subcategoría."""
    stmt = (
        update(SubcategoryCount)
        .where(SubcategoryCount.subcategory_id == subcategory_id)
        .values(count=SubcategoryCount.count + 1)
    )

    result = await db.execute(stmt)

    if result.rowcount != 1:
        raise DomainError(
            "Inconsistencia de datos: contador de subcategoría inexistente",
            status_code=500,
        )

# ============================================================================
# DECREMENTO DE CONTADOR
# ============================================================================

async def decrement_subcategory_count(
    db: AsyncSession,
    subcategory_id: int,
) -> None:
    """Decrementa el contador de una subcategoría"""
    stmt = (
        update(SubcategoryCount)
        .where(SubcategoryCount.subcategory_id == subcategory_id)
        .where(SubcategoryCount.count > 0)
        .values(count=SubcategoryCount.count - 1)
    )

    result = await db.execute(stmt)

    if result.rowcount != 1:
        raise DomainError(
            "Inconsistencia de datos: contador de subcategoría inválido",
            status_code=500,
        )
