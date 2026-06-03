from __future__ import annotations

from typing import TYPE_CHECKING

from ._validacion import exigir_texto
from .errores import HotelInvalido
from .habitacion import Habitacion

if TYPE_CHECKING:
    from .ciudad import Ciudad
    from .empleado import Empleado


class Hotel:
    """Hotel.

    - ciudad: agregación, 1-N bidireccional. Un hotel puede moverse de ciudad.
    - habitaciones: composición, 1-N bidireccional (se crean dentro del hotel).
    - empleados: 1-N unidireccional (el empleado no conoce a su hotel).
    """

    def __init__(self, nombre: str):
        self._nombre = exigir_texto(nombre, "El nombre del hotel")
        self._ciudad = None
        self._habitaciones = []
        self._empleados = []

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def ciudad(self) -> Ciudad | None:
        return self._ciudad

    @ciudad.setter
    def ciudad(self, ciudad: Ciudad | None) -> None:
        # Único punto donde se muta la pertenencia hotel-ciudad.
        # Mantiene la consistencia bidireccional con guarda de identidad,
        # delegando la mutación en métodos con intención de Ciudad (no toca
        # su lista interna directamente).
        if self._ciudad is not ciudad:
            if self._ciudad is not None:
                self._ciudad._desvincular_hotel(self)
            self._ciudad = ciudad
            if ciudad is not None:
                ciudad._vincular_hotel(self)

    def crear_habitacion(self, numero: int, tipo: str) -> Habitacion:
        if any(h.numero == numero for h in self._habitaciones):
            raise HotelInvalido(
                f"Ya existe una habitación con número {numero} en este hotel"
            )
        habitacion = Habitacion(numero, tipo, self)
        self._habitaciones.append(habitacion)
        return habitacion

    def agregar_empleado(self, empleado: Empleado) -> None:
        if empleado is not None and empleado not in self._empleados:
            self._empleados.append(empleado)

    @property
    def habitaciones(self):
        return list(self._habitaciones)

    @property
    def empleados(self):
        return list(self._empleados)

    def __str__(self) -> str:
        ciudad = self._ciudad.nombre if self._ciudad is not None else "None"
        return f"Hotel{{nombre='{self._nombre}', ciudad={ciudad}}}"

    __repr__ = __str__
