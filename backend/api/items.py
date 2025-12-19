"""
Endpoints de ítems.

Responsabilidades:
- Crear, listar, obtener, actualizar y eliminar ítems
- Gestionar subida y eliminación de imágenes
- Delegar toda la lógica de negocio en services
"""

# ============================================================================
# IMPORTS
# ============================================================================

from typing import Optional

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from modules.items.repository import get_items_by_subcategory
from modules.items.schema import ItemCreate, ItemOut, ItemUpdate
from modules.items.service import (
    create_item_service,
    delete_item_image_service,
    delete_item_service,
    get_item_service,
    update_item_service,
)
from utils.helpers import parse_item_json
from utils.image_upload import remove_file, save_temp_file

# ============================================================================
# ROUTER
# ============================================================================

router = APIRouter(tags=["items"])

# ============================================================================
# CREATE ITEM
# ============================================================================

@router.post("/", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
async def create_item_endpoint(
    payload: str = Form(...),
    file: Optional[UploadFile] = File(None),
    db: AsyncSession = Depends(get_db),
):
    """
    Crear un ítem (multipart/form-data):
    - payload: JSON string con los datos del ítem
    - file: imagen opcional
    """
    item_data = parse_item_json(payload, ItemCreate)

    tmp_path = await save_temp_file(file) if file else None
    try:
        return await create_item_service(db, item_data, tmp_path)
    finally:
        if tmp_path:
            remove_file(tmp_path)

# ============================================================================
# LIST ITEMS (BY SUBCATEGORY)
# ============================================================================

@router.get("/", response_model=list[ItemOut])
async def list_items(
    subcategory_id: int = Query(..., ge=1),
    db: AsyncSession = Depends(get_db),
):
    """Listar los ítems de una subcategoría."""
    return await get_items_by_subcategory(db, subcategory_id)

# ============================================================================
# GET ITEM BY ID
# ============================================================================

@router.get("/{item_id}", response_model=ItemOut)
async def get_item_endpoint(
    item_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Obtener un ítem por su ID."""
    return await get_item_service(db, item_id)

# ============================================================================
# UPDATE ITEM
# ============================================================================

@router.patch("/{item_id}", response_model=ItemOut)
async def update_item_endpoint(
    item_id: int,
    payload: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    db: AsyncSession = Depends(get_db),
):
    """
    Actualizar un ítem (PATCH):
    - payload: JSON string parcial (opcional)
    - file: nueva imagen (opcional)
    """
    item_update = parse_item_json(payload, ItemUpdate) if payload else ItemUpdate()

    tmp_path = await save_temp_file(file) if file else None
    try:
        return await update_item_service(db, item_id, item_update, tmp_path)
    finally:
        if tmp_path:
            remove_file(tmp_path)

# ============================================================================
# DELETE ITEM
# ============================================================================

@router.delete("/{item_id}", status_code=status.HTTP_200_OK)
async def delete_item_endpoint(item_id: int, db: AsyncSession = Depends(get_db),):
    """Eliminar un ítem completo."""
    deleted = await delete_item_service(db, item_id)
    return {
        "message": "Ítem eliminado correctamente",
        "item_id": deleted.id,
    }

# ============================================================================
# DELETE ITEM IMAGE
# ============================================================================

@router.delete("/{item_id}/image", status_code=status.HTTP_200_OK)
async def delete_item_image_endpoint(
    item_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Eliminar únicamente la imagen asociada a un ítem."""
    await delete_item_image_service(db, item_id)
    return {"message": "Imagen eliminada correctamente"}
