"""Paquete de entidades del dominio de reservas de hotel."""

from .errores import (
    ClienteInvalido,
    DominioError,
    EmpleadoInvalido,
    HotelInvalido,
    PasaporteInvalido,
    ReservaInvalida,
)
from .cargos import Cargos
from .obra_social import ObraSocial
from .persona import Persona
from .pasaporte import Pasaporte
from .legajo import Legajo
from .empleado import Empleado
from .cliente import Cliente
from .reserva import Reserva
from .habitacion import Habitacion
from .hotel import Hotel
from .ciudad import Ciudad

__all__ = [
    "DominioError",
    "PasaporteInvalido",
    "ReservaInvalida",
    "HotelInvalido",
    "ClienteInvalido",
    "EmpleadoInvalido",
    "Cargos",
    "ObraSocial",
    "Persona",
    "Pasaporte",
    "Legajo",
    "Empleado",
    "Cliente",
    "Reserva",
    "Habitacion",
    "Hotel",
    "Ciudad",
]
