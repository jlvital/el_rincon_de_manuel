"""
Gestión de imágenes de ítems y subcategorías mediante Cloudinary.

Responsabilidades:
- Subir imágenes a Cloudinary sin bloquear el event loop
- Eliminar imágenes remotas de forma segura
- Extraer public_id desde URLs de Cloudinary
"""

# ============================================================================
# IMPORTS
# ============================================================================

import asyncio
import logging
import os
from typing import Any, Dict, Optional
from urllib.parse import urlparse

import cloudinary
import cloudinary.uploader

from utils.exceptions import DomainError

logger = logging.getLogger(__name__)

# ============================================================================
# CONFIGURACIÓN DE CLOUDINARY
# ============================================================================

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
)

# ============================================================================
# HELPERS INTERNOS
# ============================================================================

async def _upload_to_cloudinary(file_path: str, folder: str) -> Dict[str, Any]:
    """Subir un archivo a Cloudinary sin bloquear el event loop."""

    def _upload_sync():
        return cloudinary.uploader.upload(file_path, folder=folder)

    try:
        return await asyncio.to_thread(_upload_sync)
    except Exception as exc:
        raise RuntimeError(f"Error subiendo imagen a Cloudinary: {exc}") from exc


def extract_public_id(image_url: str) -> Optional[str]:
    """Extraer el public_id desde una URL de Cloudinary."""
    if not image_url:
        return None

    parsed = urlparse(image_url)
    parts = parsed.path.split("/")

    try:
        upload_index = parts.index("upload")
        public_parts = parts[upload_index + 2 :]
        return "/".join(public_parts).rsplit(".", 1)[0]
    except (ValueError, IndexError):
        return None


async def _destroy_public_id(public_id: str) -> bool:
    """Eliminar una imagen por public_id en Cloudinary."""

    def _destroy_sync():
        return cloudinary.uploader.destroy(public_id)

    try:
        result = await asyncio.to_thread(_destroy_sync)
        return result.get("result") == "ok"
    except Exception:
        return False

# ============================================================================
# API PÚBLICA
# ============================================================================

async def upload_item_image(file_path: str, folder: str) -> Dict[str, Any]:
    """Subir una imagen de ítem a Cloudinary."""
    folder_clean = folder.strip().lower().replace(" ", "_")

    try:
        return await _upload_to_cloudinary(file_path, folder_clean)
    except RuntimeError as exc:
        logger.error(f"Error subiendo imagen '{file_path}': {exc}")
        raise DomainError(
            "Error subiendo la imagen",
            status_code=500,
        )


async def delete_item_image(image_url: str) -> bool:
    """Eliminar una imagen de Cloudinary."""
    public_id = extract_public_id(image_url)
    if not public_id:
        return False

    return await _destroy_public_id(public_id)


async def upload_icon_image(
    file_path: str,
    folder: str = "subcategories",
) -> Dict[str, Any]:
    """Subir un icono de subcategoría."""
    return await upload_item_image(file_path, folder)


async def delete_icon_image(image_url: str) -> bool:
    """Eliminar un icono de subcategoría."""
    return await delete_item_image(image_url)
