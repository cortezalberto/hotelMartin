from __future__ import annotations

from typing import TYPE_CHECKING

from ._validacion import exigir_texto

if TYPE_CHECKING:
    from .hotel import Hotel


class Ciudad:
    """Ciudad que contiene hoteles (agregación, 1-N bidireccional)."""

    def __init__(self, nombre: str):
        self._nombre = exigir_texto(nombre, "El nombre de la ciudad")
        self._hoteles: list[Hotel] = []

    @property
    def nombre(self) -> str:
        return self._nombre

    def agregar_hotel(self, hotel: Hotel) -> None:
        # Delega la mutación en el setter de Hotel.ciudad, que es el ÚNICO lugar
        # que coordina ambos extremos. Así se evita el doble alta que tenía el
        # original en Java (donde agregarHotel añadía a la lista y setCiudad
        # volvía a añadir sobre la misma lista).
        if hotel is not None and hotel not in self._hoteles:
            hotel.ciudad = self

    @property
    def hoteles(self) -> list[Hotel]:
        # Copia de sólo lectura, equivalente a Collections.unmodifiableList.
        return list(self._hoteles)

    def _vincular_hotel(self, hotel: Hotel) -> None:
        """Alta interna del hotel. Sólo la coordina Hotel.ciudad (package-private)."""
        self._hoteles.append(hotel)

    def _desvincular_hotel(self, hotel: Hotel) -> None:
        """Baja interna del hotel. Sólo la coordina Hotel.ciudad (package-private)."""
        self._hoteles.remove(hotel)

    def __str__(self) -> str:
        return f"Ciudad{{nombre='{self._nombre}'}}"

    __repr__ = __str__
