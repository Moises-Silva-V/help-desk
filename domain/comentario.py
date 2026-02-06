"""
Clase de dominio: Comentario
Representa un comentario en un ticket
"""
from datetime import datetime
from typing import Optional
from domain.exceptions import ValidationError


class Comentario:
    """Clase que representa un comentario en un ticket"""

    def __init__(
        self,
        id: Optional[int] = None,
        ticket_id: Optional[int] = None,
        autor_id: Optional[int] = None,
        texto: str = "",
        creado_en: Optional[datetime] = None
    ):
        self.__id = id
        self.__ticket_id = ticket_id
        self.__autor_id = autor_id
        self.__texto = texto
        self.__creado_en = creado_en or datetime.now()

    # Getters y Setters
    @property
    def id(self) -> Optional[int]:
        return self.__id

    @id.setter
    def id(self, value: int):
        self.__id = value

    @property
    def ticket_id(self) -> Optional[int]:
        return self.__ticket_id

    @ticket_id.setter
    def ticket_id(self, value: int):
        if not value or value <= 0:
            raise ValidationError("ID de ticket inválido")
        self.__ticket_id = value

    @property
    def autor_id(self) -> Optional[int]:
        return self.__autor_id

    @autor_id.setter
    def autor_id(self, value: int):
        if not value or value <= 0:
            raise ValidationError("ID de autor inválido")
        self.__autor_id = value

    @property
    def texto(self) -> str:
        return self.__texto

    @texto.setter
    def texto(self, value: str):
        if not value or len(value.strip()) < 5:
            raise ValidationError(
                "El comentario debe tener al menos 5 caracteres")
        self.__texto = value.strip()

    @property
    def creado_en(self) -> datetime:
        return self.__creado_en

    def __str__(self) -> str:
        return f"Comentario #{self.__id} en Ticket #{self.__ticket_id}"

    def __repr__(self) -> str:
        return f"Comentario(id={self.__id}, ticket_id={self.__ticket_id}, autor_id={self.__autor_id})"

    def to_dict(self) -> dict:
        """Convierte el comentario a diccionario"""
        return {
            'id': self.__id,
            'ticket_id': self.__ticket_id,
            'autor_id': self.__autor_id,
            'texto': self.__texto,
            'creado_en': self.__creado_en.isoformat() if self.__creado_en else None
        }
