from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from .errores import ReservaInvalida

if TYPE_CHECKING:
    from .cliente import Cliente
    from .habitacion import Habitacion


class Reserva:
    """Clase asociativa N-N entre Cliente y Habitacion, con datos propios.

    Inmutable por convención: no expone setters, pero sus campos siguen siendo
    accesibles (no hay inmutabilidad forzada como la de un dataclass frozen).
    Se construye y LUEGO se activa con `asignar()`, que la registra en ambos
    extremos (cliente y habitación). Una reserva que nunca fue `asignar()`-ada
    existe pero no está enlazada.
    """

    def __init__(
        self,
        cliente: Cliente,
        habitacion: Habitacion,
        check_in: date,
        check_out: date,
        precio: Decimal,
    ):
        if cliente is None:
            raise ReservaInvalida("El cliente no puede ser nulo")
        if habitacion is None:
            raise ReservaInvalida("La habitación no puede ser nula")
        if check_in is None:
            raise ReservaInvalida("La fecha de check-in no puede ser nula")
        if check_out is None:
            raise ReservaInvalida("La fecha de check-out no puede ser nula")
        if precio is None:
            raise ReservaInvalida("El precio no puede ser nulo")
        # Check-out debe ser POSTERIOR al check-in: una reserva de 0 noches no existe.
        if check_out <= check_in:
            raise ReservaInvalida("Check-out debe ser posterior al check-in (mínimo 1 noche)")
        if precio <= 0:
            raise ReservaInvalida("El precio debe ser positivo")

        self._cliente = cliente
        self._habitacion = habitacion
        self._check_in = check_in
        self._check_out = check_out
        self._precio = precio

    @property
    def cliente(self) -> Cliente:
        return self._cliente

    @property
    def habitacion(self) -> Habitacion:
        return self._habitacion

    @property
    def check_in(self) -> date:
        return self._check_in

    @property
    def check_out(self) -> date:
        return self._check_out

    @property
    def precio(self) -> Decimal:
        return self._precio

    def _se_solapa_con(self, otra: "Reserva") -> bool:
        """True si dos reservas comparten al menos una noche.

        El check-out es exclusivo: el día de salida la habitación queda libre,
        así que reservas consecutivas (check_out == check_in) NO se solapan.
        """
        return self._check_in < otra.check_out and otra.check_in < self._check_out

    def asignar(self) -> None:
        """Registra esta reserva en ambos extremos de la relación.

        Antes de enlazar, verifica que la habitación no tenga ya otra reserva
        con fechas solapadas (evita el doble booking).
        """
        for otra in self._habitacion.reservas:
            if otra != self and self._se_solapa_con(otra):
                raise ReservaInvalida(
                    f"La habitación {self._habitacion.numero} ya está reservada "
                    f"entre {otra.check_in} y {otra.check_out}"
                )
        self._cliente.agregar_reserva(self)
        self._habitacion.agregar_reserva(self)

    def __str__(self) -> str:
        return (
            f"Reserva{{cliente={self._cliente.nombre} {self._cliente.apellido}, "
            f"habitacion={self._habitacion.numero}, "
            f"checkIn={self._check_in}, checkOut={self._check_out}, "
            f"precio={self._precio}}}"
        )

    # __repr__ legible: al imprimir una lista de reservas se usa repr(), no str().
    __repr__ = __str__

    def __eq__(self, other) -> bool:
        if self is other:
            return True
        if not isinstance(other, Reserva):
            return False
        # El precio se excluye intencionalmente (igual que en Reserva.java).
        return (
            self._cliente == other._cliente
            and self._habitacion == other._habitacion
            and self._check_in == other._check_in
            and self._check_out == other._check_out
        )

    def __hash__(self) -> int:
        return hash((self._cliente, self._habitacion, self._check_in, self._check_out))
