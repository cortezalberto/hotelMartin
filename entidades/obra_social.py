from enum import Enum, auto


class ObraSocial(Enum):
    """Obras sociales posibles de un cliente (enum, equivalente a ObraSocial.java)."""

    OSDE = auto()
    PAMI = auto()
    SANCOR = auto()

    def __str__(self) -> str:
        return self.name
