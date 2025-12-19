"""
Endpoints de subcategorías.

Responsabilidades:
- Listar subcategorías por categoría
- Crear, editar y eliminar subcategorías
- Delegar toda la lógica de negocio en el service
"""

# ============================================================================
# IMPORTS
# ============================================================================

from typing import Optional

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from modules.categories.model import Category
from modules.subcategories.schema import (
    SubcategoryCreate,
    SubcategoryOut,
    SubcategoryUpdate,
)
from modules.subcategories.service import (
    create_subcategory_service,
    delete_subcategory_service,
    get_subcategories_by_category_service,
    update_subcategory_service,
)
from utils.exceptions import DomainError
from utils.helpers import parse_item_json
from utils.image_upload import remove_file, save_temp_file

# ============================================================================
# ROUTER
# ============================================================================

router = APIRouter(tags=["subcategories"])

# ============================================================================
# ENDPOINTS
# ============================================================================

@router.get("/{category_id}", response_model=list[SubcategoryOut])
async def list_subcategories(category_id: int, db: AsyncSession = Depends(get_db),):
    """Listar subcategorías de una categoría."""
    category = await db.get(Category, category_id)
    if not category:
        raise DomainError(
            "Categoría no encontrada",
            status_code=404,
        )

    return await get_subcategories_by_category_service(db, category_id)


@router.post(
    "/", response_model=SubcategoryOut, status_code=status.HTTP_201_CREATED,)
async def add_subcategory(
    payload: str = Form(...),
    icon_file: Optional[UploadFile] = File(None),
    db: AsyncSession = Depends(get_db),
):
    """Crear una nueva subcategoría."""
    subcat_data = parse_item_json(payload, SubcategoryCreate)

    tmp_path = await save_temp_file(icon_file) if icon_file else None
    try:
        return await create_subcategory_service(db, subcat_data, tmp_path)
    finally:
        if tmp_path:
            remove_file(tmp_path)


@router.patch("/{subcat_id}", response_model=SubcategoryOut)
async def patch_subcategory(
    subcat_id: int,
    data: SubcategoryUpdate,
    icon_file: Optional[UploadFile] = File(None),
    db: AsyncSession = Depends(get_db),
):
    """Actualizar una subcategoría existente."""
    tmp_path = await save_temp_file(icon_file) if icon_file else None
    try:
        return await update_subcategory_service(db, subcat_id, data, tmp_path)
    finally:
        if tmp_path:
            remove_file(tmp_path)


@router.delete("/{subcat_id}", status_code=status.HTTP_200_OK)
async def remove_subcategory(
    subcat_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Eliminar una subcategoría si no tiene ítems asociados."""
    return await delete_subcategory_service(db, subcat_id)
