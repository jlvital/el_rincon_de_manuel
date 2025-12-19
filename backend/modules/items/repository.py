"""
Repositorio de ítems.

Responsabilidades:
- Encapsular operaciones CRUD de Item y ClothesInfo
- Ejecutar consultas con relaciones cargadas explícitamente
- No contener lógica de negocio ni control de transacciones
"""

# ============================================================================
# IMPORTS
# ============================================================================

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from modules.items.model import ClothesInfo, Item

# ============================================================================
# ITEM — OPERACIONES CRUD
# ============================================================================

async def create_item(db: AsyncSession, item: Item) -> Item:
    """Insertar un nuevo ítem en la sesión."""
    db.add(item)
    await db.flush()
    return item


async def get_item(db: AsyncSession, item_id: int) -> Item | None:
    """Obtener un ítem por ID con todas las relaciones cargadas."""
    stmt = (
        select(Item)
        .where(Item.id == item_id)
        .options(
            selectinload(Item.clothes_info),
            selectinload(Item.subcategory).selectinload(
                # Protección ante accesos posteriores a category
                Item.subcategory.property.mapper.class_.category
            ),
        )
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def get_items_by_subcategory(
    db: AsyncSession,
    subcategory_id: int,
) -> list[Item]:
    """Obtener todos los ítems de una subcategoría."""
    stmt = (
        select(Item)
        .where(Item.subcategory_id == subcategory_id)
        .options(
            selectinload(Item.clothes_info),
            selectinload(Item.subcategory).selectinload(
                Item.subcategory.property.mapper.class_.category
            ),
        )
    )
    result = await db.execute(stmt)
    return result.scalars().all()


async def update_item(db: AsyncSession, item: Item) -> Item:
    """Persistir cambios de un ítem previamente cargado."""
    db.add(item)
    await db.flush()
    return item


async def delete_item(db: AsyncSession, item: Item) -> None:
    """Eliminar un ítem de la base de datos."""
    await db.delete(item)
    await db.flush()

# ============================================================================
# CLOTHES_INFO — OPERACIONES CRUD
# ============================================================================

async def create_clothes_info(
    db: AsyncSession,
    clothes_info: ClothesInfo,
) -> ClothesInfo:
    """Insertar un registro ClothesInfo."""
    db.add(clothes_info)
    await db.flush()
    return clothes_info


async def get_clothes_info(
    db: AsyncSession,
    item_id: int,
) -> ClothesInfo | None:
    """Obtener ClothesInfo asociado a un ítem."""
    stmt = select(ClothesInfo).where(ClothesInfo.item_id == item_id)
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def update_clothes_info(
    db: AsyncSession,
    clothes_info: ClothesInfo,
) -> ClothesInfo:
    """Persistir cambios de un registro ClothesInfo."""
    db.add(clothes_info)
    await db.flush()
    return clothes_info


async def delete_clothes_info(
    db: AsyncSession,
    clothes_info: ClothesInfo,
) -> None:
    """Eliminar ClothesInfo asociado a un ítem."""
    await db.delete(clothes_info)
    await db.flush()
