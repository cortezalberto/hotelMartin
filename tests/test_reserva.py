"""Reserva: clase asociativa N-N con datos propios, alta en dos fases, igualdad."""
from datetime import date
from decimal import Decimal

import pytest

from entidades import Cliente, Hotel, ObraSocial, Reserva


@pytest.fixture
def cliente():
    return Cliente("Ana", "Gomez", ObraSocial.OSDE)


@pytest.fixture
def habitacion():
    return Hotel("Sol Andino").crear_habitacion(101, "Doble")


def _reserva(cliente, habitacion, precio="250000.00"):
    return Reserva(
        cliente, habitacion, date(2025, 9, 10), date(2025, 9, 15), Decimal(precio)
    )


def test_reserva_recien_creada_no_esta_enlazada(cliente, habitacion):
    # Fase 1: construir. Todavía NO debe figurar en cliente ni habitación.
    _reserva(cliente, habitacion)
    assert cliente.reservas == []
    assert habitacion.reservas == []


def test_asignar_enlaza_ambos_extremos(cliente, habitacion):
    # Fase 2: asignar.
    reserva = _reserva(cliente, habitacion)
    reserva.asignar()
    assert reserva in cliente.reservas
    assert reserva in habitacion.reservas


def test_asignar_no_duplica(cliente, habitacion):
    reserva = _reserva(cliente, habitacion)
    reserva.asignar()
    reserva.asignar()
    assert cliente.reservas.count(reserva) == 1
    assert habitacion.reservas.count(reserva) == 1


def test_igualdad_ignora_el_precio(cliente, habitacion):
    r1 = _reserva(cliente, habitacion, "100.00")
    r2 = _reserva(cliente, habitacion, "999.99")
    assert r1 == r2
    assert hash(r1) == hash(r2)


def test_reservas_distintas_por_fecha(cliente, habitacion):
    r1 = Reserva(cliente, habitacion, date(2025, 1, 1), date(2025, 1, 5), Decimal("1"))
    r2 = Reserva(cliente, habitacion, date(2025, 2, 1), date(2025, 2, 5), Decimal("1"))
    assert r1 != r2


def test_reservas_son_solo_lectura(cliente, habitacion):
    reserva = _reserva(cliente, habitacion)
    reserva.asignar()
    cliente.reservas.append("basura")
    assert "basura" not in cliente.reservas


def test_repr_de_reserva_es_legible_en_listas(cliente, habitacion):
    # Al imprimir una LISTA de reservas se usa __repr__, no __str__.
    # No debe aparecer la representación por defecto (<... object at 0x...>).
    reserva = _reserva(cliente, habitacion)
    reserva.asignar()
    salida = repr(cliente.reservas)
    assert "Reserva{" in salida
    assert "object at 0x" not in salida


# ----- B7: una habitación no admite reservas con fechas solapadas -----

def test_reservas_solapadas_en_misma_habitacion_fallan(cliente, habitacion):
    r1 = Reserva(cliente, habitacion, date(2025, 9, 10), date(2025, 9, 15), Decimal("1"))
    r1.asignar()
    r2 = Reserva(cliente, habitacion, date(2025, 9, 12), date(2025, 9, 18), Decimal("1"))
    with pytest.raises(ValueError):
        r2.asignar()
    # La reserva conflictiva no quedó registrada en ningún extremo.
    assert r2 not in habitacion.reservas
    assert r2 not in cliente.reservas


def test_reservas_consecutivas_no_solapan(cliente, habitacion):
    # check_out de una == check_in de la otra: el día de salida la habitación se libera.
    r1 = Reserva(cliente, habitacion, date(2025, 9, 10), date(2025, 9, 15), Decimal("1"))
    r1.asignar()
    r2 = Reserva(cliente, habitacion, date(2025, 9, 15), date(2025, 9, 20), Decimal("1"))
    r2.asignar()
    assert r2 in habitacion.reservas


def test_reasignar_la_misma_reserva_no_se_considera_solape(cliente, habitacion):
    reserva = _reserva(cliente, habitacion)
    reserva.asignar()
    reserva.asignar()  # idempotente: no debe verse a sí misma como solape
    assert habitacion.reservas.count(reserva) == 1
