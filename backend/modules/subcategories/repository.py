"""
Repositorio de subcategorías.

Responsabilidades:
- Encapsular el acceso a datos de subcategorías
- Gestionar la obtención e inyección del contador de ítems
- No contener lógica de negocio ni validaciones de dominio
"""

# ============================================================================
# IMPORTS
# ============================================================================

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from modules.subcategories.model import Subcategory, SubcategoryCount

# ============================================================================
# OBTENER SUBCATEGORÍA POR ID
# ============================================================================

async def get_subcategory_by_id(
    db: AsyncSession,
    subcat_id: int,
) -> Subcategory | None:
    """Obtener una subcategoría por ID."""
    stmt = (
        select(Subcategory)
        .where(Subcategory.id == subcat_id)
        .options(
            selectinload(Subcategory.category),
        )
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()

# ============================================================================
# OBTENER SUBCATEGORÍA POR ID CON CONTADOR
# ============================================================================

async def get_subcategory_with_count(
    db: AsyncSession,
    subcat_id: int,
) -> Subcategory | None:
    """Obtener una subcategoría junto con su contador de ítems."""
    stmt = (
        select(Subcategory, SubcategoryCount.count)
        .join(
            SubcategoryCount,
            Subcategory.id == SubcategoryCount.subcategory_id,
            isouter=True,
        )
        .where(Subcategory.id == subcat_id)
    )

    result = await db.execute(stmt)
    row = result.one_or_none()

    if not row:
        return None

    subcat, count = row
    subcat.count = count or 0  # atributo dinámico (no persistente)
    return subcat

# ============================================================================
# OBTENER SUBCATEGORÍAS POR CATEGORÍA
# ============================================================================

async def get_subcategories_by_category(
    db: AsyncSession,
    category_id: int,
) -> list[Subcategory]:
    """
    Obtener subcategorías de una categoría con el contador de ítems inyectado
    como atributo dinámico `subcat.count`.
    """
    stmt = (
        select(Subcategory, SubcategoryCount.count)
        .join(
            SubcategoryCount,
            Subcategory.id == SubcategoryCount.subcategory_id,
            isouter=True,
        )
        .where(Subcategory.category_id == category_id)
        .order_by(Subcategory.name.asc())
    )

    result = await db.execute(stmt)

    subcategories: list[Subcategory] = []
    for subcat, count in result.all():
        subcat.count = count or 0  # atributo dinámico (no persistente)
        subcategories.append(subcat)

    return subcategories

# ============================================================================
# CREAR SUBCATEGORÍA
# ============================================================================

async def create_subcategory(
    db: AsyncSession,
    subcat: Subcategory,
) -> Subcategory:
    """Crear una nueva subcategoría e inicializar su contador."""
    db.add(subcat)
    await db.flush()  # Necesario para obtener subcat.id

    count = SubcategoryCount(
        subcategory_id=subcat.id,
        count=0,
    )
    db.add(count)
    await db.flush()

    return subcat

# ============================================================================
# ACTUALIZAR SUBCATEGORÍA
# ============================================================================

async def update_subcategory(
    db: AsyncSession,
    subcat: Subcategory,
    fields_to_update: dict,
) -> Subcategory:
    """Actualizar campos de una subcategoría existente."""
    for key, value in fields_to_update.items():
        setattr(subcat, key, value)

    await db.flush()
    return subcat

# ============================================================================
# ELIMINAR SUBCATEGORÍA
# ============================================================================

async def delete_subcategory(
    db: AsyncSession,
    subcat: Subcategory,
) -> bool:
    """Eliminar una subcategoría y su contador asociado."""
    stmt = select(SubcategoryCount).where(
        SubcategoryCount.subcategory_id == subcat.id
    )
    result = await db.execute(stmt)
    subcat_count = result.scalar_one_or_none()

    if subcat_count:
        await db.delete(subcat_count)

    await db.delete(subcat)
    await db.flush()
    return True

# ============================================================================
# OBTENER SUBCATEGORÍA POR NOMBRE
# ============================================================================

async def get_subcategory_by_name(
    db: AsyncSession,
    name: str,
) -> Subcategory | None:
    """Obtener una subcategoría por su nombre (unicidad global)."""
    stmt = (
        select(Subcategory)
        .where(Subcategory.name == name)
        .options(
            selectinload(Subcategory.category),
        )
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()
