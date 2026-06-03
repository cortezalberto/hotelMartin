from __future__ import annotations

from typing import TYPE_CHECKING

from ._validacion import exigir_texto

if TYPE_CHECKING:
    from .empleado import Empleado


class Legajo:
    """Legajo de un empleado. Relación 1-1 BIDIRECCIONAL con Empleado.

    Ambos extremos se mantienen sincronizados: setear el empleado del legajo
    setea el legajo del empleado, con guarda de identidad para evitar
    recursión infinita.
    """

    def __init__(self, numero: str):
        self._numero = exigir_texto(numero, "El número de legajo")
        self._empleado = None

    @property
    def numero(self) -> str:
        return self._numero

    @property
    def empleado(self) -> Empleado | None:
        return self._empleado

    @empleado.setter
    def empleado(self, empleado: Empleado | None) -> None:
        if self._empleado is not empleado:
            anterior = self._empleado
            # Setea el campo propio ANTES de tocar el otro extremo: así la guarda
            # de identidad corta la recursión cuando el otro setter rebota acá.
            self._empleado = empleado
            # Desvincula al empleado anterior: su legajo ya no es éste.
            if anterior is not None and anterior.legajo is self:
                anterior.legajo = None
            # Sincroniza el nuevo extremo sólo si todavía no apunta a este legajo.
            if empleado is not None and empleado.legajo is not self:
                empleado.legajo = self

    def __str__(self) -> str:
        emp = (
            f"{self._empleado.nombre} {self._empleado.apellido}"
            if self._empleado is not None
            else "None"
        )
        return f"Legajo{{numero='{self._numero}', empleado={emp}}}"

    __repr__ = __str__
