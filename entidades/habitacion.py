from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .hotel import Hotel
    from .reserva import Reserva


class Habitacion:
    """Habitación de un hotel. Composición fuerte con Hotel (1-N bidireccional).

    No tiene sentido fuera de un hotel: se crea mediante `Hotel.crear_habitacion`,
    no instanciándola directamente desde afuera.
    """

    def __init__(self, numero: int, tipo: str, hotel: Hotel):
        if tipo is None:
            raise ValueError("El tipo de habitación no puede ser nulo")
        if hotel is None:
            raise ValueError("El hotel no puede ser nulo")
        self._numero = numero
        self._tipo = tipo
        self._hotel = hotel
        self._reservas = []

    @property
    def numero(self) -> int:
        return self._numero

    @property
    def tipo(self) -> str:
        return self._tipo

    @property
    def hotel(self) -> Hotel:
        return self._hotel

    @property
    def reservas(self) -> list[Reserva]:
        return list(self._reservas)

    def agregar_reserva(self, reserva: Reserva) -> None:
        if reserva is not None and reserva not in self._reservas:
            self._reservas.append(reserva)

    def __str__(self) -> str:
        return (
            f"Habitacion{{numero={self._numero}, tipo='{self._tipo}', "
            f"hotel={self._hotel.nombre}}}"
        )

    __repr__ = __str__
