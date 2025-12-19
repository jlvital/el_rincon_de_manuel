"""
Endpoints de categorías.

Responsabilidades:
- Exponer las categorías existentes del sistema
- Servir datos de solo lectura (no hay lógica de negocio)
"""

# ============================================================================
# IMPORTS
# ============================================================================

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_db
from modules.categories.model import Category
from modules.categories.schema import CategoryOut

# ============================================================================
# ROUTER
# ============================================================================

router = APIRouter(tags=["categories"])

# ============================================================================
# ENDPOINTS
# ============================================================================

@router.get("/", response_model=list[CategoryOut])
async def list_categories(
    db: AsyncSession = Depends(get_db),
):
    """Listar todas las categorías existentes."""
    result = await db.execute(select(Category))
    return result.scalars().all()
