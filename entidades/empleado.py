from __future__ import annotations

from typing import TYPE_CHECKING

from .errores import EmpleadoInvalido
from .persona import Persona

if TYPE_CHECKING:
    from .cargos import Cargos
    from .legajo import Legajo


class Empleado(Persona):
    """Empleado de un hotel. Hereda de Persona ("es-una" Persona).

    - cargo: enum Cargos (1-1).
    - legajo: relación 1-1 BIDIRECCIONAL con Legajo.
    """

    def __init__(self, nombre: str, apellido: str, cargo: Cargos):
        super().__init__(nombre, apellido)
        if cargo is None:
            raise EmpleadoInvalido("El cargo no puede ser nulo")
        self._cargo = cargo
        self._legajo: Legajo | None = None

    @property
    def cargo(self) -> Cargos:
        return self._cargo

    @cargo.setter
    def cargo(self, cargo: Cargos) -> None:
        if cargo is None:
            raise EmpleadoInvalido("El cargo no puede ser nulo")
        self._cargo = cargo

    @property
    def legajo(self) -> Legajo | None:
        return self._legajo

    @legajo.setter
    def legajo(self, legajo: Legajo | None) -> None:
        if self._legajo is not legajo:
            # Desvincula el legajo anterior antes de enlazar el nuevo.
            if self._legajo is not None:
                self._legajo.empleado = None
            self._legajo = legajo
            if legajo is not None:
                legajo.empleado = self

    def __str__(self) -> str:
        legajo = self._legajo.numero if self._legajo is not None else "None"
        return (
            f"Empleado{{nombre='{self._nombre}', apellido='{self._apellido}', "
            f"cargo={self._cargo}, legajo={legajo}}}"
        )

    __repr__ = __str__
