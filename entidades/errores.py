"""Excepciones de dominio del sistema de reservas.

Todas heredan de `ValueError`, así que el código (y los tests) que capturan
`ValueError` siguen funcionando sin cambios. La jerarquía propia permite, además,
capturar errores por tipo de regla cuando hace falta granularidad.
"""


class DominioError(ValueError):
    """Error base de cualquier regla de negocio violada."""


class PasaporteInvalido(DominioError):
    """El número de pasaporte no respeta el formato esperado."""


class ReservaInvalida(DominioError):
    """La reserva viola una regla de negocio (fechas, precio o solapamiento)."""


class HotelInvalido(DominioError):
    """Operación inválida sobre un hotel (p. ej. número de habitación duplicado)."""


class ClienteInvalido(DominioError):
    """Datos de cliente inválidos (p. ej. obra social faltante)."""


class EmpleadoInvalido(DominioError):
    """Datos de empleado inválidos (p. ej. cargo faltante)."""
