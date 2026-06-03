from enum import Enum, auto


class Cargos(Enum):
    """Cargos posibles de un empleado (enum, equivalente a Cargos.java)."""

    Gerente = auto()
    Administrativo = auto()
    Conserje = auto()

    def __str__(self) -> str:
        # Imita la salida de un enum de Java: imprime el nombre de la constante.
        return self.name
