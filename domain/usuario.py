"""
Clase de dominio: Usuario
Representa un usuario del sistema con roles
"""
from datetime import datetime
from typing import Optional


class Usuario:
    """Clase que representa un usuario del sistema"""

    # Roles válidos del sistema
    ROLES_VALIDOS = ['AGENTE', 'SUPERVISOR', 'PUBLICADOR']

    def __init__(
        self,
        id: Optional[int] = None,
        username: str = "",
        email: str = "",
        password_hash: str = "",
        role: str = "PUBLICADOR",
        creado_en: Optional[datetime] = None
    ):
        self.__id = id
        self.__username = username
        self.__email = email
        self.__password_hash = password_hash
        self.__role = role
        self.__creado_en = creado_en or datetime.now()

    # Getters y Setters (encapsulamiento)
    @property
    def id(self) -> Optional[int]:
        return self.__id

    @id.setter
    def id(self, value: int):
        self.__id = value

    @property
    def username(self) -> str:
        return self.__username

    @username.setter
    def username(self, value: str):
        if not value or len(value) < 3:
            raise ValueError("Username debe tener al menos 3 caracteres")
        self.__username = value

    @property
    def email(self) -> str:
        return self.__email

    @email.setter
    def email(self, value: str):
        if not value or '@' not in value:
            raise ValueError("Email inválido")
        self.__email = value

    @property
    def password_hash(self) -> str:
        return self.__password_hash

    @password_hash.setter
    def password_hash(self, value: str):
        self.__password_hash = value

    @property
    def role(self) -> str:
        return self.__role

    @role.setter
    def role(self, value: str):
        if value not in self.ROLES_VALIDOS:
            raise ValueError(
                f"Rol inválido. Debe ser: {', '.join(self.ROLES_VALIDOS)}")
        self.__role = value

    @property
    def creado_en(self) -> datetime:
        return self.__creado_en

    # Métodos de validación de roles
    def es_supervisor(self) -> bool:
        """Verifica si el usuario es supervisor"""
        return self.__role == 'SUPERVISOR'

    def es_agente(self) -> bool:
        """Verifica si el usuario es agente"""
        return self.__role == 'AGENTE'

    def es_publicador(self) -> bool:
        """Verifica si el usuario es publicador"""
        return self.__role == 'PUBLICADOR'

    def puede_asignar_tickets(self) -> bool:
        """Solo supervisores pueden asignar tickets"""
        return self.es_supervisor()

    def puede_atender_tickets(self) -> bool:
        """Agentes y supervisores pueden atender tickets"""
        return self.es_agente() or self.es_supervisor()

    def __str__(self) -> str:
        return f"Usuario({self.__username}, {self.__role})"

    def __repr__(self) -> str:
        return f"Usuario(id={self.__id}, username='{self.__username}', role='{self.__role}')"

    def to_dict(self) -> dict:
        """Convierte el usuario a diccionario"""
        return {
            'id': self.__id,
            'username': self.__username,
            'email': self.__email,
            'role': self.__role,
            'creado_en': self.__creado_en.isoformat() if self.__creado_en else None
        }
