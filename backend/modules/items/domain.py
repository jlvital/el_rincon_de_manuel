"""
Reglas de dominio de ítems.

Responsabilidades:
- Determinar comportamientos específicos según la categoría
- Validar coherencia entre tipo de ítem y persona asociada
- Aplicar reglas de negocio para información de ropa (talla y temporada)
"""

# ============================================================================
# IMPORTS
# ============================================================================

from modules.categories.model import Category
from modules.items.schema import ItemTypeEnum
from utils.exceptions import DomainError

# ============================================================================
# CATEGORÍA
# ============================================================================

def is_ropa(category: Category) -> bool:
    """Indicar si la categoría corresponde a Ropa."""
    return category.name == "Ropa"


# ============================================================================
# ITEM TYPE ↔ PERSON
# ============================================================================

def check_person(item_type: ItemTypeEnum, person: str | None) -> None:
    """Validar la coherencia entre item_type y person."""
    if item_type in (ItemTypeEnum.PRESTADO, ItemTypeEnum.REGALADO):
        if not person or not person.strip():
            raise DomainError(
                "El campo 'person' es obligatorio para ítems prestados o regalados"
            )
    elif item_type == ItemTypeEnum.COMPRADO:
        if person:
            raise DomainError(
                "El campo 'person' solo se permite para ítems prestados o regalados"
            )


# ============================================================================
# SUBCATEGORY ↔ CATEGORY
# ============================================================================

def check_subcategory_category(subcategory, category_id: int) -> None:
    """Validar que la subcategoría pertenezca a la categoría indicada."""
    if subcategory.category_id != category_id:
        raise DomainError("La subcategoría no pertenece a la categoría indicada")


# ============================================================================
# CLOTHES INFO — REGLAS GENERALES
# ============================================================================

def check_clothes_allowed(category: Category, clothes_info) -> None:
    """Validar que solo los ítems de Ropa puedan tener clothes_info."""
    if not is_ropa(category) and clothes_info:
        raise DomainError("Los ítems que no son de Ropa no pueden tener clothes_info")


def check_clothes_required(
    category: Category,
    clothes_info,
    existing_clothes_info=None,
) -> None:
    """Validar que los ítems de Ropa tengan siempre clothes_info."""
    if is_ropa(category) and not clothes_info and not existing_clothes_info:
        raise DomainError(
            "Para la categoría Ropa es obligatorio indicar talla y temporada"
        )
