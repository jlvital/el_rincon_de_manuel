"""
Funciones técnicas de soporte para la migración de subcategorías.

Responsabilidades:
- Migrar ítems entre categorías
- Eliminar información específica de ropa cuando aplica
- Detectar ítems incompletos para bloquear migraciones inválidas
"""

# ============================================================================
# IMPORTS
# ============================================================================

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from modules.items.model import ClothesInfo, Item

# ============================================================================
# MIGRACIÓN DE ÍTEMS ENTRE CATEGORÍAS
# ============================================================================

async def migrate_items_to_new_category(
    db: AsyncSession,
    subcat_id: int,
    new_category_id: int,
) -> None:
    """
    Actualiza el category_id de todos los ítems
    asociados a una subcategoría.
    """
    await db.execute(
        update(Item)
        .where(Item.subcategory_id == subcat_id)
        .values(category_id=new_category_id)
    )
    await db.flush()

# ============================================================================
# LIMPIEZA DE CLOTHES_INFO
# ============================================================================

async def delete_clothes_info_if_needed(
    db: AsyncSession,
    subcat_id: int,
    from_ropa: bool,
    to_ropa: bool,
) -> None:
    """
    Elimina ClothesInfo cuando una subcategoría migra
    DESDE 'Ropa' hacia otra categoría.
    """
    if from_ropa and not to_ropa:
        subquery = (
            select(Item.id)
            .where(Item.subcategory_id == subcat_id)
            .scalar_subquery()
        )

        await db.execute(
            delete(ClothesInfo).where(ClothesInfo.item_id.in_(subquery))
        )
        await db.flush()

# ============================================================================
# VALIDACIÓN PREVIA A MIGRACIÓN A ROPA
# ============================================================================

async def get_items_missing_clothes_info(
    db: AsyncSession,
    subcat_id: int,
) -> list[int]:
    """
    Devuelve los IDs de ítems de una subcategoría
    que NO tienen ClothesInfo.

    Se usa para bloquear migraciones hacia la categoría 'Ropa'.
    """
    stmt = (
        select(Item.id)
        .outerjoin(ClothesInfo, ClothesInfo.item_id == Item.id)
        .where(Item.subcategory_id == subcat_id)
        .where(ClothesInfo.id.is_(None))
    )

    result = await db.execute(stmt)
    return result.scalars().all()
