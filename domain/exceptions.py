"""
Excepciones personalizadas para el sistema HelpDesk
"""


class DomainError(Exception):
    """Excepción base para errores de dominio"""

    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class AuthError(DomainError):
    """Error de autenticación"""


class ValidationError(DomainError):
    """Error de validación de datos"""


class NotFoundError(DomainError):
    """Error cuando no se encuentra un recurso"""


class PermissionError(DomainError):
    """Error de permisos insuficientes"""


class StateTransitionError(DomainError):
    """Error en transición de estados de ticket"""


class DatabaseError(DomainError):
    """Error de base de datos"""
