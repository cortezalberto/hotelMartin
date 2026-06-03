from abc import ABC

from ._validacion import exigir_texto


class Persona(ABC):
    """Superclase abstracta de Cliente y Empleado.

    No puede instanciarse directamente (igual que `abstract class Persona` en Java).
    """

    def __init__(self, nombre: str, apellido: str):
        if type(self) is Persona:
            raise TypeError("Persona es abstracta y no puede instanciarse directamente")
        # Equivalente a los campos `protected` de Java.
        self._nombre = exigir_texto(nombre, "El nombre")
        self._apellido = exigir_texto(apellido, "El apellido")

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def apellido(self) -> str:
        return self._apellido

    def __str__(self) -> str:
        return f"Persona{{nombre='{self._nombre}', apellido='{self._apellido}'}}"

    __repr__ = __str__
