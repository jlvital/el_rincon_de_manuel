"""
Utilidades para el manejo de archivos temporales.

Responsabilidades:
- Guardar archivos subidos de forma temporal en disco
- Eliminar archivos locales de forma segura
"""

# ============================================================================
# IMPORTS
# ============================================================================

import os
import shutil
import tempfile

from fastapi import UploadFile

# ============================================================================
# FUNCIONES DE MANEJO DE ARCHIVOS
# ============================================================================

async def save_temp_file(file: UploadFile) -> str:
    """Guardar un archivo temporalmente en disco y devolver su ruta."""
    try:
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            shutil.copyfileobj(file.file, tmp)
            return tmp.name
    finally:
        # Asegura el cierre del archivo subido, incluso si ocurre un error
        file.file.close()


def remove_file(path: str) -> None:
    """Eliminar un archivo local si existe."""
    if path and os.path.exists(path):
        os.remove(path)
