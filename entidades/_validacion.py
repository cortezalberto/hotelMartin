"""Helpers de validación reutilizables (DRY)."""
from __future__ import annotations

from .errores import DominioError


def exigir_texto(valor: str, campo: str) -> str:
    """Devuelve `valor` si es un texto no vacío; si no, lanza DominioError.

    Unifica el patrón `if x is None / if not x.strip()` repetido en varias
    entidades (Persona, Hotel, Ciudad, Legajo).
    """
    if valor is None or not valor.strip():
        raise DominioError(f"{campo} no puede ser nulo ni estar vacío")
    return valor
