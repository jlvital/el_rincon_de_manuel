"""
Servicios de subcategorías.

Responsabilidades:
- Orquestar la creación, actualización y eliminación de subcategorías
- Aplicar reglas de dominio mediante funciones puras
- Coordinar repositorios, contadores y migraciones
- Gestionar efectos externos (Cloudinary) de forma segura
"""

# ============================================================================
# IMPORTS
# ============================================================================

import logging

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from modules.categories.model import Category
from modules.items.image_handler import delete_icon_image, upload_icon_image
from modules.subcategories.domain import (
    check_can_migrate_to_ropa,
    check_category_exists,
    check_empty,
    check_exists,
    check_new_category_exists,
    check_unique,
    check_unique_except,
)
from modules.subcategories.model import Subcategory, SubcategoryCount
from modules.subcategories.repository import (
    create_subcategory as repo_create_subcategory,
    delete_subcategory as repo_delete_subcategory,
    get_subcategories_by_category,
    get_subcategory_by_id,
    get_subcategory_by_name,
    get_subcategory_with_count,
    update_subcategory as repo_update_subcategory,
)
from modules.subcategories.schema import SubcategoryCreate, SubcategoryUpdate
from modules.subcategories.update import (
    delete_clothes_info_if_needed,
    get_items_missing_clothes_info,
    migrate_items_to_new_category,
)
from utils.exceptions import DomainError
from utils.validators import normalize_subcategory_name, validate_subcategory_name

logger = logging.getLogger(__name__)

# ============================================================================
# GET
# ============================================================================

async def get_subcategories_by_category_service(
    db: AsyncSession,
    category_id: int,
) -> list[Subcategory]:
    """Devuelve las subcategorías de una categoría con sus contadores."""
    return await get_subcategories_by_category(db, category_id)

# ============================================================================
# CREATE
# ============================================================================

async def create_subcategory_service(
    db: AsyncSession,
    subcat_data: SubcategoryCreate,
    icon_path: str | None = None,
) -> Subcategory:
    """Crea una nueva subcategoría personalizada. Puede incluir icono opcional."""

    raw_name = validate_subcategory_name(subcat_data.name)
    normalized_name = normalize_subcategory_name(raw_name)

    icon_url: str | None = None
    if icon_path:
        try:
            upload_result = await upload_icon_image(icon_path, folder="subcategories")
            icon_url = upload_result.get("secure_url")
        except Exception:
            logger.exception("Error subiendo icono de subcategoría")
            raise DomainError("No se pudo subir el icono")

    try:
        async with db.begin():

            existing = await get_subcategory_by_name(db, normalized_name)
            check_unique(
                existing,
                f"La subcategoría '{normalized_name}' ya existe",
            )

            category = await db.get(Category, subcat_data.category_id)
            check_category_exists(category)

            subcat = Subcategory(
                name=normalized_name,
                category_id=subcat_data.category_id,
                is_custom=True,
                icon_url=icon_url,
            )

            created = await repo_create_subcategory(db, subcat)
            return await get_subcategory_with_count(db, created.id)

    except IntegrityError:
        logger.warning(
            "IntegrityError creando subcategoría '%s'", normalized_name
        )
        raise DomainError(f"La subcategoría '{normalized_name}' ya existe")

# ============================================================================
# UPDATE
# ============================================================================

async def update_subcategory_service(
    db: AsyncSession,
    subcat_id: int,
    data: SubcategoryUpdate,
    icon_path: str | None = None,
) -> Subcategory:
    """
    Actualiza una subcategoría existente:
    - nombre
    - categoría (con migración)
    - icono
    """

    new_icon_url: str | None = None
    if icon_path:
        try:
            upload_result = await upload_icon_image(icon_path, folder="subcategories")
            new_icon_url = upload_result.get("secure_url")
        except Exception:
            logger.exception("Error subiendo icono de subcategoría")
            raise DomainError("No se pudo subir el icono")

    try:
        async with db.begin():

            subcat = await get_subcategory_by_id(db, subcat_id)
            check_exists(subcat, "La subcategoría no existe")

            old_icon_url = subcat.icon_url
            old_category = await db.get(Category, subcat.category_id)
            fields_to_update: dict = {}

            # Nombre
            if data.name is not None:
                normalized = normalize_subcategory_name(data.name)

                existing = await get_subcategory_by_name(db, normalized)
                check_unique_except(
                    existing,
                    subcat_id,
                    "Ya existe otra subcategoría con ese nombre",
                )
                fields_to_update["name"] = normalized

            # Cambio de categoría
            if data.category_id is not None and data.category_id != subcat.category_id:
                new_category = await db.get(Category, data.category_id)
                check_new_category_exists(new_category)

                migrating_to_ropa = new_category.name.lower() == "ropa"
                migrating_from_ropa = old_category.name.lower() == "ropa"

                if migrating_to_ropa:
                    missing = await get_items_missing_clothes_info(db, subcat_id)
                    check_can_migrate_to_ropa(len(missing))

                fields_to_update["category_id"] = data.category_id
                await repo_update_subcategory(db, subcat, fields_to_update)

                await migrate_items_to_new_category(db, subcat_id, data.category_id)
                await delete_clothes_info_if_needed(
                    db,
                    subcat_id,
                    migrating_from_ropa,
                    migrating_to_ropa,
                )

            elif fields_to_update:
                await repo_update_subcategory(db, subcat, fields_to_update)

            # Icono
            if new_icon_url:
                await repo_update_subcategory(
                    db,
                    subcat,
                    {"icon_url": new_icon_url},
                )

        # Borrar icono antiguo FUERA de DB
        if new_icon_url and old_icon_url:
            await delete_icon_image(old_icon_url)

        return subcat

    except IntegrityError:
        logger.warning(
            "IntegrityError actualizando subcategoría %s", subcat_id
        )
        raise DomainError("Error de integridad al actualizar la subcategoría")

# ============================================================================
# DELETE
# ============================================================================

async def delete_subcategory_service(
    db: AsyncSession,
    subcat_id: int,
) -> bool:
    """Elimina una subcategoría si no contiene ítems."""

    async with db.begin():

        subcat = await get_subcategory_by_id(db, subcat_id)
        check_exists(subcat, "La subcategoría no existe")

        subcat_count = await db.get(SubcategoryCount, subcat_id)
        check_empty(subcat_count.count if subcat_count else 0)

        icon_url = subcat.icon_url
        await repo_delete_subcategory(db, subcat)

    if icon_url:
        await delete_icon_image(icon_url)

    return True
