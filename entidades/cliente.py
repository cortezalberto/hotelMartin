from __future__ import annotations

from typing import TYPE_CHECKING

from .errores import ClienteInvalido
from .persona import Persona

if TYPE_CHECKING:
    from .obra_social import ObraSocial
    from .pasaporte import Pasaporte
    from .reserva import Reserva


class Cliente(Persona):
    """Cliente del hotel. Hereda de Persona ("es-una" Persona).

    - pasaporte: 1-1 unidireccional (puede no tener).
    - reservas: 1-N bidireccional con Reserva.
    - obra_social: enum ObraSocial (1-1).
    """

    def __init__(self, nombre: str, apellido: str, obra_social: ObraSocial):
        super().__init__(nombre, apellido)
        if obra_social is None:
            raise ClienteInvalido("La obra social no puede ser nula")
        self._obra_social = obra_social
        self._pasaporte: Pasaporte | None = None
        self._reservas: list[Reserva] = []

    @property
    def pasaporte(self) -> Pasaporte | None:
        return self._pasaporte

    @pasaporte.setter
    def pasaporte(self, pasaporte: Pasaporte | None) -> None:
        # Sin validación, igual que el setter de Java.
        self._pasaporte = pasaporte

    def agregar_reserva(self, reserva: Reserva) -> None:
        if reserva is not None and reserva not in self._reservas:
            self._reservas.append(reserva)

    @property
    def reservas(self) -> list[Reserva]:
        # Copia de sólo lectura, equivalente a Collections.unmodifiableList.
        return list(self._reservas)

    @property
    def obra_social(self) -> ObraSocial:
        return self._obra_social

    def __str__(self) -> str:
        return (
            f"Cliente{{nombre='{self._nombre}', apellido='{self._apellido}', "
            f"pasaporte={self._pasaporte}, obraSocial={self._obra_social}}}"
        )

    __repr__ = __str__
