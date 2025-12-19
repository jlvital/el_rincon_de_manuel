"""
Helpers para parseo y validación de JSON hacia modelos Pydantic.

Responsabilidades:
- Convertir strings JSON en modelos Pydantic
- Centralizar errores de formato y validación
- Dar soporte a formularios PATCH con modelos parciales
"""

# ============================================================================
# IMPORTS
# ============================================================================

import json
from typing import Type

from pydantic import BaseModel, ValidationError

from utils.exceptions import DomainError


# ============================================================================
# HELPERS JSON → PYDANTIC
# ============================================================================

def parse_item_json(item_str: str, model_cls: Type[BaseModel]) -> BaseModel:
    """Parsear y validar un JSON string contra un modelo Pydantic."""
    if not item_str:
        # El campo item es obligatorio en operaciones de creación
        raise DomainError(
            "El cuerpo 'item' es obligatorio",
            status_code=422,
        )

    try:
        data = json.loads(item_str)
    except json.JSONDecodeError:
        # El JSON no tiene un formato válido
        raise DomainError(
            "Formato JSON inválido en el campo 'item'",
            status_code=422,
        )

    try:
        return model_cls.model_validate(data)
    except ValidationError as exc:
        # Se agregan los errores de validación en un solo mensaje legible
        errors: list[str] = []

        for err in exc.errors():
            loc = ".".join(str(x) for x in err.get("loc", []))
            msg = err.get("msg", "Valor inválido")
            errors.append(f"{loc}: {msg}")

        raise DomainError(
            "Error de validación: " + " | ".join(errors),
            status_code=422,
        )


def parse_optional_item_json(
    item_str: str | None,
    model_cls: Type[BaseModel],
) -> BaseModel:
    """Parsear JSON opcional, devolviendo un modelo vacío si no existe."""
    if not item_str:
        # En PATCH, la ausencia del campo implica no modificarlo
        return model_cls()

    return parse_item_json(item_str, model_cls)
