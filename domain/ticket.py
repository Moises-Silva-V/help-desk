"""
Clase de dominio: Ticket
Representa un ticket de soporte con estados y transiciones
"""
from datetime import datetime
from typing import Optional
from domain.exceptions import StateTransitionError, ValidationError


class Ticket:
    """Clase que representa un ticket de soporte"""

    # Estados válidos del sistema
    ESTADO_ABIERTO = 'ABIERTO'
    ESTADO_EN_PROCESO = 'EN_PROCESO'
    ESTADO_EN_ESPERA = 'EN_ESPERA'
    ESTADO_RESUELTO = 'RESUELTO'
    ESTADO_CERRADO = 'CERRADO'

    ESTADOS_VALIDOS = [
        ESTADO_ABIERTO,
        ESTADO_EN_PROCESO,
        ESTADO_EN_ESPERA,
        ESTADO_RESUELTO,
        ESTADO_CERRADO
    ]

    # Transiciones válidas de estados
    TRANSICIONES_VALIDAS = {
        ESTADO_ABIERTO: [ESTADO_EN_PROCESO, ESTADO_CERRADO],
        ESTADO_EN_PROCESO: [ESTADO_EN_ESPERA, ESTADO_RESUELTO, ESTADO_CERRADO],
        ESTADO_EN_ESPERA: [ESTADO_EN_PROCESO, ESTADO_CERRADO],
        ESTADO_RESUELTO: [ESTADO_CERRADO, ESTADO_EN_PROCESO],
        ESTADO_CERRADO: []  # Estado final, no permite transiciones
    }

    def __init__(
        self,
        id: Optional[int] = None,
        titulo: str = "",
        descripcion: str = "",
        estado: str = ESTADO_ABIERTO,
        creado_por: Optional[int] = None,
        asignado_a: Optional[int] = None,
        creado_en: Optional[datetime] = None,
        actualizado_en: Optional[datetime] = None
    ):
        self.__id = id
        self.__titulo = titulo
        self.__descripcion = descripcion
        self.__estado = estado
        self.__creado_por = creado_por
        self.__asignado_a = asignado_a
        self.__creado_en = creado_en or datetime.now()
        self.__actualizado_en = actualizado_en

    # Getters y Setters
    @property
    def id(self) -> Optional[int]:
        return self.__id

    @id.setter
    def id(self, value: int):
        self.__id = value

    @property
    def titulo(self) -> str:
        return self.__titulo

    @titulo.setter
    def titulo(self, value: str):
        if not value or len(value.strip()) == 0:
            raise ValidationError("El título es obligatorio")
        if len(value) > 120:
            raise ValidationError("El título no puede exceder 120 caracteres")
        self.__titulo = value.strip()

    @property
    def descripcion(self) -> str:
        return self.__descripcion

    @descripcion.setter
    def descripcion(self, value: str):
        if not value or len(value.strip()) < 10:
            raise ValidationError(
                "La descripción debe tener al menos 10 caracteres")
        self.__descripcion = value.strip()

    @property
    def estado(self) -> str:
        return self.__estado

    @estado.setter
    def estado(self, value: str):
        if value not in self.ESTADOS_VALIDOS:
            raise ValidationError(
                f"Estado inválido. Debe ser: {', '.join(self.ESTADOS_VALIDOS)}")
        self.__estado = value

    @property
    def creado_por(self) -> Optional[int]:
        return self.__creado_por

    @creado_por.setter
    def creado_por(self, value: int):
        self.__creado_por = value

    @property
    def asignado_a(self) -> Optional[int]:
        return self.__asignado_a

    @asignado_a.setter
    def asignado_a(self, value: Optional[int]):
        self.__asignado_a = value

    @property
    def creado_en(self) -> datetime:
        return self.__creado_en

    @property
    def actualizado_en(self) -> Optional[datetime]:
        return self.__actualizado_en

    @actualizado_en.setter
    def actualizado_en(self, value: datetime):
        self.__actualizado_en = value

    # Métodos de negocio
    def esta_cerrado(self) -> bool:
        """Verifica si el ticket está cerrado"""
        return self.__estado == self.ESTADO_CERRADO

    def esta_abierto(self) -> bool:
        """Verifica si el ticket está abierto"""
        return self.__estado == self.ESTADO_ABIERTO

    def puede_transicionar_a(self, nuevo_estado: str) -> bool:
        """Verifica si el ticket puede transicionar al nuevo estado"""
        if nuevo_estado not in self.ESTADOS_VALIDOS:
            return False
        return nuevo_estado in self.TRANSICIONES_VALIDAS.get(self.__estado, [])

    def cambiar_estado(self, nuevo_estado: str, es_supervisor: bool = False) -> None:
        """
        Cambia el estado del ticket validando transiciones

        Args:
            nuevo_estado: El nuevo estado a asignar
            es_supervisor: Si es supervisor, puede hacer transiciones especiales
        """
        if self.esta_cerrado():
            raise StateTransitionError(
                "No se puede cambiar el estado de un ticket CERRADO")

        # Supervisor puede cerrar directamente tickets ABIERTOS (tickets inválidos)
        if es_supervisor and self.__estado == self.ESTADO_ABIERTO and nuevo_estado == self.ESTADO_CERRADO:
            self.__estado = nuevo_estado
            self.__actualizado_en = datetime.now()
            return

        # Supervisor puede reabrir tickets RESUELTOS a EN_PROCESO
        if es_supervisor and self.__estado == self.ESTADO_RESUELTO and nuevo_estado == self.ESTADO_EN_PROCESO:
            self.__estado = nuevo_estado
            self.__actualizado_en = datetime.now()
            return

        # Validar transición normal
        if not self.puede_transicionar_a(nuevo_estado):
            raise StateTransitionError(
                f"No se puede cambiar de {self.__estado} a {nuevo_estado}. "
                f"Transiciones válidas: {', '.join(self.TRANSICIONES_VALIDAS.get(self.__estado, []))}"
            )

        self.__estado = nuevo_estado
        self.__actualizado_en = datetime.now()

    def asignar_agente(self, agente_id: int) -> None:
        """Asigna el ticket a un agente"""
        self.__asignado_a = agente_id
        self.__actualizado_en = datetime.now()

    def __str__(self) -> str:
        return f"Ticket #{self.__id}: {self.__titulo} [{self.__estado}]"

    def __repr__(self) -> str:
        return f"Ticket(id={self.__id}, titulo='{self.__titulo}', estado='{self.__estado}')"

    def to_dict(self) -> dict:
        """Convierte el ticket a diccionario"""
        return {
            'id': self.__id,
            'titulo': self.__titulo,
            'descripcion': self.__descripcion,
            'estado': self.__estado,
            'creado_por': self.__creado_por,
            'asignado_a': self.__asignado_a,
            'creado_en': self.__creado_en.isoformat() if self.__creado_en else None,
            'actualizado_en': self.__actualizado_en.isoformat() if self.__actualizado_en else None
        }
