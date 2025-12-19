"""
Excepciones de dominio del backend.

Responsabilidades:
- Representar errores de negocio de forma transversal
- Evitar acoplamiento directo con la capa HTTP
"""


class DomainError(Exception):
    """Excepción para errores de dominio (reglas de negocio)."""

    def __init__(self, message: str, status_code: int = 400):
        # Mensaje legible del error
        self.message = message

        # Código HTTP sugerido para la capa API
        self.status_code = status_code

        super().__init__(message)
