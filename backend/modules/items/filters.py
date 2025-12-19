"""
Filtros y agregaciones de ítems.

Responsabilidades:
- Obtener listados básicos de ítems
- Aplicar filtros avanzados por atributos
- Generar agregaciones para vistas resumidas del inventario
"""

# ============================================================================
# IMPORTS
# ============================================================================

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.items.domain import CategoryEnum
from modules.items.model import (
    ClothesInfo,
    Item,
    ItemTypeEnum,
    SeasonEnum,
    SizeEnum,
)
from modules.subcategories.model import Subcategory

# ============================================================================
# LISTADO BÁSICO
# ============================================================================

async def get_items(
    db: AsyncSession,
    category_id: int | None = None,
    subcategory_id: int | None = None,
    skip: int = 0,
    limit: int = 20,
) -> list[Item]:
    """Obtener ítems con filtros básicos por categoría y subcategoría."""
    query = select(Item).join(Item.subcategory)

    if category_id:
        query = query.where(Subcategory.category_id == category_id)

    if category_id == CategoryEnum.ROPA:
        query = query.join(Item.clothes_info)

    if subcategory_id:
        query = query.where(Item.subcategory_id == subcategory_id)

    query = apply_default_order(query, category_id).offset(skip).limit(limit)

    result = await db.execute(query)
    return result.scalars().all()

# ============================================================================
# ORDENACIÓN POR DEFECTO
# ============================================================================

def apply_default_order(query, category_id: int):
    """
    Orden por defecto:
    - Ropa: talla → temporada → fecha
    - Accesorios / Equipamiento: tipo → fecha
    """
    if category_id == CategoryEnum.ROPA:
        return query.order_by(
            ClothesInfo.size.asc(),
            ClothesInfo.season.asc(),
            Item.created_at.asc(),
        )

    return query.order_by(
        case(
            (Item.item_type == ItemTypeEnum.COMPRADO, 1),
            (Item.item_type == ItemTypeEnum.PRESTADO, 2),
            (Item.item_type == ItemTypeEnum.REGALADO, 3),
        ),
        Item.created_at.asc(),
    )

# ============================================================================
# FILTROS AVANZADOS
# ============================================================================

async def filter_items(
    db: AsyncSession,
    category_id: int | None = None,
    subcategory_id: int | None = None,
    season: SeasonEnum | None = None,
    size: SizeEnum | None = None,
    color: str | None = None,
    item_type: ItemTypeEnum | None = None,
    skip: int = 0,
    limit: int = 20,
) -> list[Item]:
    """Filtrar ítems según múltiples criterios opcionales."""
    query = select(Item).join(Item.subcategory)

    # Solo se hace join con ClothesInfo si es necesario
    join_clothes = bool(season or size)
    if join_clothes:
        query = query.join(Item.clothes_info)

    if category_id:
        query = query.where(Subcategory.category_id == category_id)

    if subcategory_id:
        query = query.where(Item.subcategory_id == subcategory_id)

    if color:
        query = query.where(Item.color.ilike(f"%{color}%"))

    if item_type:
        query = query.where(Item.item_type == item_type)

    if season:
        query = query.where(ClothesInfo.season == season)

    if size:
        query = query.where(ClothesInfo.size == size)

    query = apply_default_order(query, category_id)

    query = query.offset(skip).limit(limit)

    result = await db.execute(query)
    return result.scalars().all()

# ============================================================================
# AGREGACIONES
# ============================================================================

async def aggregate_by_season(db: AsyncSession) -> list[dict]:
    """Agregar ítems de ropa por temporada y subcategoría."""
    query = (
        select(
            ClothesInfo.season.label("season"),
            Subcategory.id.label("subcategory_id"),
            Subcategory.name.label("subcategory_name"),
            func.count(Item.id).label("count"),
        )
        .join(Item, ClothesInfo.item_id == Item.id)
        .join(Subcategory, Item.subcategory_id == Subcategory.id)
        .group_by(ClothesInfo.season, Subcategory.id, Subcategory.name)
        .order_by(ClothesInfo.season.asc(), Subcategory.name.asc())
    )

    result = await db.execute(query)
    rows = result.all()

    season_map: dict[SeasonEnum, dict] = {}

    for row in rows:
        season_map.setdefault(
            row.season,
            {
                "season": row.season,
                "total": 0,
                "subcategories": [],
            },
        )

        season_map[row.season]["subcategories"].append(
            {
                "subcategory_id": row.subcategory_id,
                "subcategory_name": row.subcategory_name,
                "count": row.count,
            }
        )
        season_map[row.season]["total"] += row.count

    return list(season_map.values())


async def aggregate_by_size(db: AsyncSession) -> list[dict]:
    """Agregar ítems de ropa por talla y subcategoría."""
    query = (
        select(
            ClothesInfo.size.label("size"),
            Subcategory.id.label("subcategory_id"),
            Subcategory.name.label("subcategory_name"),
            func.count(Item.id).label("count"),
        )
        .join(Item, ClothesInfo.item_id == Item.id)
        .join(Subcategory, Item.subcategory_id == Subcategory.id)
        .group_by(ClothesInfo.size, Subcategory.id, Subcategory.name)
        .order_by(ClothesInfo.size.asc(), Subcategory.name.asc())
    )

    result = await db.execute(query)
    rows = result.all()

    size_map: dict[SizeEnum, dict] = {}

    for row in rows:
        size_map.setdefault(
            row.size,
            {
                "size": row.size,
                "total": 0,
                "subcategories": [],
            },
        )

        size_map[row.size]["subcategories"].append(
            {
                "subcategory_id": row.subcategory_id,
                "subcategory_name": row.subcategory_name,
                "count": row.count,
            }
        )
        size_map[row.size]["total"] += row.count

    return list(size_map.values())


async def aggregate_by_color(db: AsyncSession) -> list[dict]:
    """Agregar ítems por color y subcategoría."""
    query = (
        select(
            Item.color.label("color"),
            Subcategory.id.label("subcategory_id"),
            Subcategory.name.label("subcategory_name"),
            func.count(Item.id).label("count"),
        )
        .join(Subcategory, Item.subcategory_id == Subcategory.id)
        .group_by(Item.color, Subcategory.id, Subcategory.name)
        .order_by(Item.color.asc(), Subcategory.name.asc())
    )

    result = await db.execute(query)
    rows = result.all()

    color_map: dict[str | None, dict] = {}

    for row in rows:
        color_map.setdefault(
            row.color,
            {
                "color": row.color,
                "total": 0,
                "subcategories": [],
            },
        )

        color_map[row.color]["subcategories"].append(
            {
                "subcategory_id": row.subcategory_id,
                "subcategory_name": row.subcategory_name,
                "count": row.count,
            }
        )
        color_map[row.color]["total"] += row.count

    return list(color_map.values())


async def aggregate_by_type(db: AsyncSession) -> list[dict]:
    """Agregar ítems por tipo (Comprado, Prestado o Regalado)."""
    query = (
        select(
            Item.item_type.label("item_type"),
            Subcategory.id.label("subcategory_id"),
            Subcategory.name.label("subcategory_name"),
            func.count(Item.id).label("count"),
        )
        .join(Subcategory, Item.subcategory_id == Subcategory.id)
        .group_by(Item.item_type, Subcategory.id, Subcategory.name)
        .order_by(Item.item_type.asc(), Subcategory.name.asc())
    )

    result = await db.execute(query)
    rows = result.all()

    type_map: dict[ItemTypeEnum, dict] = {}

    for row in rows:
        type_map.setdefault(
            row.item_type,
            {
                "item_type": row.item_type,
                "total": 0,
                "subcategories": [],
            },
        )

        type_map[row.item_type]["subcategories"].append(
            {
                "subcategory_id": row.subcategory_id,
                "subcategory_name": row.subcategory_name,
                "count": row.count,
            }
        )
        type_map[row.item_type]["total"] += row.count

    return list(type_map.values())
