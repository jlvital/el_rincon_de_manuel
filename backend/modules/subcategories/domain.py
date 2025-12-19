"""
Reglas de dominio de subcategorías.

Responsabilidades:
- Validar existencia y unicidad de subcategorías
- Garantizar coherencia al migrar entre categorías
- Proteger operaciones de eliminación según reglas de negocio
"""

# ============================================================================
# IMPORTS
# ============================================================================

from utils.exceptions import DomainError

# ============================================================================
# EXISTENCIA
# ============================================================================

def check_exists(entity, message: str) -> None:
    """Validar que una entidad exista."""
    if not entity:
        raise DomainError(message)

# ============================================================================
# UNICIDAD
# ============================================================================

def check_unique(existing, message: str) -> None:
    """Validar que no exista otra entidad con el mismo valor único."""
    if existing:
        raise DomainError(message)


def check_unique_except(existing, current_id: int, message: str) -> None:
    """Validar unicidad permitiendo excluir la entidad actual."""
    if existing and existing.id != current_id:
        raise DomainError(message)

# ============================================================================
# CATEGORÍA
# ============================================================================

def check_category_exists(category) -> None:
    """Validar que la categoría exista."""
    if not category:
        raise DomainError("La categoría indicada no existe")


def check_new_category_exists(category) -> None:
    """Validar que la nueva categoría exista."""
    if not category:
        raise DomainError("La nueva categoría no existe")

# ============================================================================
# MIGRACIÓN A ROPA
# ============================================================================

def check_can_migrate_to_ropa(missing_items_count: int) -> None:
    """Validar que todos los ítems tengan ClothesInfo antes de migrar a Ropa."""
    if missing_items_count > 0:
        raise DomainError(
            "No se puede migrar a ropa: "
            f"hay {missing_items_count} ítems sin ClothesInfo"
        )

# ============================================================================
# ELIMINACIÓN
# ============================================================================

def check_empty(count: int) -> None:
    """Validar que la subcategoría no tenga ítems asociados."""
    if count > 0:
        raise DomainError(
            f"No se puede eliminar la subcategoría: contiene {count} ítems"
        )
