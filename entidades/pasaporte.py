import re

from .errores import PasaporteInvalido


class Pasaporte:
    """Pasaporte de un cliente. Inmutable (1-1 unidireccional con Cliente)."""

    _PATRON = re.compile(r"[A-Z]{2}-\d{6}")

    def __init__(self, numero: str):
        if numero is None:
            raise PasaporteInvalido("El número de pasaporte no puede ser nulo")
        # `fullmatch` reproduce el comportamiento de String.matches() de Java
        # (la expresión debe cubrir TODA la cadena).
        if not self._PATRON.fullmatch(numero):
            raise PasaporteInvalido("Formato de pasaporte inválido. Debe ser como XX-123456")
        self._numero = numero

    @property
    def numero(self) -> str:
        return self._numero

    def __str__(self) -> str:
        return f"Pasaporte{{numero='{self._numero}'}}"

    __repr__ = __str__
