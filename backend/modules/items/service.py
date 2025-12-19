"""
Servicio de ítems.

Responsabilidades:
- Orquestar la creación, edición y borrado de ítems
- Gestionar la subida y eliminación de imágenes
- Aplicar reglas de dominio y mantener contadores de subcategorías
"""

# ============================================================================
# IMPORTS
# ============================================================================

import logging
from typing import Optional

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from modules.categories.model import Category
from modules.items.domain import (
    check_clothes_allowed,
    check_clothes_required,
    check_person,
    check_subcategory_category,
    is_ropa,
)
from modules.items.image_handler import delete_item_image, upload_item_image
from modules.items.model import ClothesInfo, Item
from modules.items.repository import (
    create_clothes_info as repo_create_clothes_info,
    create_item as repo_create_item,
    delete_clothes_info as repo_delete_clothes_info,
    delete_item as repo_delete_item,
    update_item as repo_update_item,
)
from modules.subcategories.counters import (
    decrement_subcategory_count,
    increment_subcategory_count,
)
from modules.subcategories.model import Subcategory
from modules.subcategories.repository import (
    create_subcategory as repo_create_subcategory,
    get_subcategory_by_name,
)
from utils.exceptions import DomainError
from utils.validators import normalize_subcategory_name, validate_subcategory_name

logger = logging.getLogger(__name__)

# ============================================================================
# OBTENCIÓN DE ÍTEMS
# ============================================================================

async def get_item_service(db: AsyncSession, item_id: int) -> Item:
    """Devolver un ítem por ID con todas sus relaciones cargadas."""
    stmt = (
        select(Item)
        .where(Item.id == item_id)
        .options(
            selectinload(Item.clothes_info),
            selectinload(Item.subcategory).selectinload(Subcategory.category),
        )
    )

    result = await db.execute(stmt)
    item = result.scalar_one_or_none()

    if not item:
        raise DomainError("Item no encontrado", status_code=404)

    return item


async def get_items_by_subcategory_service(
    db: AsyncSession,
    subcategory_id: int,
) -> list[Item]:
    """Devolver todos los ítems de una subcategoría."""
    subcategory = await db.get(Subcategory, subcategory_id)
    if not subcategory:
        raise DomainError("La subcategoría indicada no existe", status_code=404)

    stmt = (
        select(Item)
        .where(Item.subcategory_id == subcategory_id)
        .options(
            selectinload(Item.clothes_info),
            selectinload(Item.subcategory).selectinload(Subcategory.category),
        )
    )

    result = await db.execute(stmt)
    return result.scalars().all()

# ============================================================================
# SUBCATEGORÍA — GET OR CREATE
# ============================================================================

async def get_or_create_subcategory(
    db: AsyncSession,
    category_id: int,
    subcategory_name: str,
) -> Subcategory:
    """Obtener una subcategoría existente o crearla si no existe."""
    raw_name = validate_subcategory_name(subcategory_name)
    normalized = normalize_subcategory_name(raw_name)

    existing = await get_subcategory_by_name(db, normalized)
    if existing:
        check_subcategory_category(existing, category_id)
        return existing

    subcat = Subcategory(
        name=normalized,
        category_id=category_id,
        is_custom=True,
    )

    try:
        return await repo_create_subcategory(db, subcat)
    except IntegrityError:
        # Posible carrera de concurrencia: intentar recuperar la subcategoría
        recovered = await get_subcategory_by_name(db, normalized)
        if recovered:
            return recovered

        raise DomainError(
            "Error inesperado creando la subcategoría",
            status_code=500,
        )

# ============================================================================
# CREACIÓN DE ÍTEM
# ============================================================================

async def create_item_service(
    db: AsyncSession,
    item_data,
    image_path: Optional[str] = None,
) -> Item:
    """Crear un nuevo ítem."""
    image_url: str | None = None

    # Subir imagen ANTES de la transacción
    if image_path:
        try:
            upload = await upload_item_image(image_path, folder="items")
            image_url = upload.get("secure_url")
        except Exception:
            raise DomainError("No se pudo subir la imagen", status_code=422)

    try:
        async with db.begin():
            category = await db.get(Category, item_data.category_id)
            if not category:
                raise DomainError("La categoría indicada no existe")

            # Subcategoría
            if item_data.subcategory_name:
                subcategory = await get_or_create_subcategory(
                    db,
                    item_data.category_id,
                    item_data.subcategory_name,
                )
            else:
                subcategory = await db.get(Subcategory, item_data.subcategory_id)
                if not subcategory:
                    raise DomainError("La subcategoría indicada no existe")

            check_subcategory_category(subcategory, item_data.category_id)

            # Validaciones de dominio
            check_person(item_data.item_type, item_data.person)
            check_clothes_allowed(category, item_data.clothes_info)
            check_clothes_required(category, item_data.clothes_info)

            # Crear ítem
            item = Item(
                category_id=item_data.category_id,
                subcategory_id=subcategory.id,
                item_type=item_data.item_type,
                person=item_data.person,
                brand=item_data.brand,
                color=item_data.color,
                notes=item_data.notes,
                image_url=image_url,
            )

            await repo_create_item(db, item)

            # ClothesInfo (solo para Ropa)
            if is_ropa(category):
                await repo_create_clothes_info(
                    db,
                    ClothesInfo(
                        item_id=item.id,
                        size=item_data.clothes_info.size,
                        season=item_data.clothes_info.season,
                    ),
                )

            await increment_subcategory_count(db, subcategory.id)

    except DomainError:
        if image_url:
            await delete_item_image(image_url)
        raise

    except Exception:
        logger.exception("Error inesperado creando item")
        if image_url:
            await delete_item_image(image_url)
        raise DomainError("Error interno creando el ítem", status_code=500)

    return await get_item_service(db, item.id)

# ============================================================================
# ACTUALIZACIÓN DE ÍTEM
# ============================================================================

async def update_item_service(
    db: AsyncSession,
    item_id: int,
    item_update,
    image_path: Optional[str] = None,
) -> Item:
    """Actualizar un ítem existente."""
    new_image_url: str | None = None
    old_image_url: str | None = None

    # Subir nueva imagen ANTES de la transacción
    if image_path:
        try:
            upload = await upload_item_image(image_path, folder="items")
            new_image_url = upload.get("secure_url")
        except Exception:
            raise DomainError("No se pudo subir la imagen", status_code=422)

    try:
        async with db.begin():
            item = await db.get(Item, item_id)
            if not item:
                raise DomainError("El ítem indicado no existe")

            target_category_id = item_update.category_id or item.category_id
            target_category = await db.get(Category, target_category_id)
            if not target_category:
                raise DomainError("La categoría objetivo no existe")

            # Subcategoría
            new_subcategory_id = item.subcategory_id

            if item_update.subcategory_name:
                sub = await get_or_create_subcategory(
                    db,
                    target_category_id,
                    item_update.subcategory_name,
                )
                new_subcategory_id = sub.id
            elif item_update.subcategory_id:
                sub = await db.get(Subcategory, item_update.subcategory_id)
                if not sub:
                    raise DomainError("La subcategoría objetivo no existe")
                check_subcategory_category(sub, target_category_id)
                new_subcategory_id = sub.id

            if new_subcategory_id != item.subcategory_id:
                await decrement_subcategory_count(db, item.subcategory_id)
                await increment_subcategory_count(db, new_subcategory_id)
                item.subcategory_id = new_subcategory_id

            item.category_id = target_category_id

            # Imagen
            if new_image_url:
                old_image_url = item.image_url
                item.image_url = new_image_url

            # Campos simples
            for key, value in item_update.model_dump(exclude_unset=True).items():
                if key not in {
                    "subcategory_name",
                    "subcategory_id",
                    "category_id",
                    "clothes_info",
                }:
                    setattr(item, key, value)

            # Validaciones finales
            check_person(item.item_type, item.person)
            check_clothes_required(
                target_category,
                item_update.clothes_info,
                item.clothes_info,
            )

            # ClothesInfo
            if is_ropa(target_category):
                ci = item_update.clothes_info
                if ci:
                    if item.clothes_info:
                        if ci.size is not None:
                            item.clothes_info.size = ci.size
                        if ci.season is not None:
                            item.clothes_info.season = ci.season
                    else:
                        await repo_create_clothes_info(
                            db,
                            ClothesInfo(
                                item_id=item.id,
                                size=ci.size,
                                season=ci.season,
                            ),
                        )
            else:
                if item.clothes_info:
                    await repo_delete_clothes_info(db, item.clothes_info)
                    item.clothes_info = None

            await repo_update_item(db, item)

    except DomainError:
        if new_image_url:
            await delete_item_image(new_image_url)
        raise

    except Exception:
        logger.exception("Error inesperado actualizando item")
        if new_image_url:
            await delete_item_image(new_image_url)
        raise DomainError("Error interno actualizando el ítem", status_code=500)

    # Borrar imagen antigua DESPUÉS del commit
    if old_image_url:
        await delete_item_image(old_image_url)

    return await get_item_service(db, item.id)

# ============================================================================
# ELIMINACIÓN DE ÍTEM
# ============================================================================

async def delete_item_service(db: AsyncSession, item_id: int) -> Item:
    """Eliminar un ítem y actualizar contadores."""
    async with db.begin():
        item = await db.get(Item, item_id)
        if not item:
            raise DomainError("El ítem indicado no existe.")

        await repo_delete_item(db, item)
        await decrement_subcategory_count(db, item.subcategory_id)

    if item.image_url:
        await delete_item_image(item.image_url)

    return item

# ============================================================================
# ELIMINACIÓN DE IMAGEN
# ============================================================================

async def delete_item_image_service(db: AsyncSession, item_id: int) -> Item:
    """Eliminar únicamente la imagen asociada a un ítem."""
    async with db.begin():
        item = await db.get(Item, item_id)
        if not item:
            raise DomainError("El ítem indicado no existe")

        if not item.image_url:
            raise DomainError("El ítem no tiene imagen")

        image_url = item.image_url

        ok = await delete_item_image(image_url)
        if not ok:
            raise DomainError("No se pudo borrar la imagen remota")

        item.image_url = None
        await repo_update_item(db, item)

    return item
