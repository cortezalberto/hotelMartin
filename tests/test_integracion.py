"""Test de integración end-to-end: arma el grafo de objetos del dominio
(como en main.py) y verifica que todas las relaciones quedan consistentes.
"""
from datetime import date
from decimal import Decimal

import pytest

from entidades import (
    Cargos,
    Ciudad,
    Cliente,
    Empleado,
    Hotel,
    Legajo,
    ObraSocial,
    Pasaporte,
    Reserva,
)


@pytest.fixture
def escenario():
    """Reproduce el grafo de objetos de main.py."""
    mendoza = Ciudad("Mendoza")
    san_juan = Ciudad("San Juan")

    sol_andino = Hotel("Sol Andino")
    cordillera = Hotel("Cordillera Suites")
    oeste = Hotel("Oeste")

    mendoza.agregar_hotel(sol_andino)
    mendoza.agregar_hotel(cordillera)
    san_juan.agregar_hotel(oeste)

    hab101 = sol_andino.crear_habitacion(101, "Doble")
    hab102 = sol_andino.crear_habitacion(102, "Suite")

    cliente = Cliente("Ana", "Gomez", ObraSocial.OSDE)
    cliente.pasaporte = Pasaporte("AR-123456")

    Reserva(cliente, hab101, date(2025, 9, 10), date(2025, 9, 15), Decimal("250000.00")).asignar()
    Reserva(cliente, hab102, date(2025, 12, 1), date(2025, 12, 3), Decimal("180000.00")).asignar()

    empleado = Empleado("Juan", "Perez", Cargos.Gerente)
    empleado.legajo = Legajo("LEG-001")
    sol_andino.agregar_empleado(empleado)

    return locals()


def test_ciudad_hotel_bidireccional(escenario):
    mendoza, sol_andino, cordillera = (
        escenario["mendoza"], escenario["sol_andino"], escenario["cordillera"]
    )
    assert sol_andino in mendoza.hoteles
    assert cordillera in mendoza.hoteles
    assert len(mendoza.hoteles) == 2
    assert sol_andino.ciudad is mendoza


def test_hotel_habitaciones_composicion(escenario):
    sol_andino, hab101 = escenario["sol_andino"], escenario["hab101"]
    assert len(sol_andino.habitaciones) == 2
    assert hab101.hotel is sol_andino


def test_cliente_pasaporte_y_reservas(escenario):
    cliente = escenario["cliente"]
    assert cliente.pasaporte.numero == "AR-123456"
    assert len(cliente.reservas) == 2


def test_reservas_navegables_desde_la_habitacion(escenario):
    cliente, hab101 = escenario["cliente"], escenario["hab101"]
    assert len(hab101.reservas) == 1
    assert hab101.reservas[0].cliente is cliente


def test_empleado_legajo_bidireccional_y_en_hotel(escenario):
    empleado, sol_andino = escenario["empleado"], escenario["sol_andino"]
    assert empleado.legajo.numero == "LEG-001"
    assert empleado.legajo.empleado is empleado
    assert empleado in sol_andino.empleados
