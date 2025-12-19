# ============================================================
# IMPORTS
# ============================================================

import re

from utils.exceptions import DomainError

# ============================================================
# Constantes
# ============================================================

_SUBCATEGORY_NAME_RE = re.compile(r"^[A-Za-zÁÉÍÓÚÑáéíóúñ0-9 ]+$")

# ============================================================
# Validadores de dominio (strings / nombres)
# ============================================================


def validate_subcategory_name(name: str) -> str:
    """
    Valida el nombre de una subcategoría a nivel de dominio.
    Devuelve el nombre limpio (strip), pero NO normalizado.
    """
    if not name or not name.strip():
        raise DomainError("El nombre no puede estar vacío")

    clean = name.strip()

    if _SUBCATEGORY_NAME_RE.match(clean) is None:
        raise DomainError("Nombre con caracteres inválidos")

    return clean


def normalize_subcategory_name(name: str) -> str:
    """
    Normaliza nombres eliminando espacios sobrantes y capitalizando
    solo la primera letra del nombre.
    """
    if not name:
        return ""

    cleaned = " ".join(name.split())
    return cleaned[0].upper() + cleaned[1:]
