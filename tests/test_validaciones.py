"""Validaciones en constructores y setters."""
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


@pytest.mark.parametrize("nombre", [None, "", "   "])
def test_persona_nombre_invalido(nombre):
    with pytest.raises((ValueError, TypeError)):
        Cliente(nombre, "Gomez", ObraSocial.OSDE)


def test_cliente_requiere_obra_social():
    with pytest.raises(ValueError):
        Cliente("Ana", "Gomez", None)


def test_empleado_requiere_cargo():
    with pytest.raises(ValueError):
        Empleado("Juan", "Perez", None)


def test_empleado_set_cargo_none_falla():
    empleado = Empleado("Juan", "Perez", Cargos.Gerente)
    with pytest.raises(ValueError):
        empleado.cargo = None


@pytest.mark.parametrize("nombre", [None, "", "   "])
def test_hotel_nombre_invalido(nombre):
    with pytest.raises((ValueError, TypeError)):
        Hotel(nombre)


@pytest.mark.parametrize("nombre", [None, "", "   "])
def test_ciudad_nombre_invalido(nombre):
    with pytest.raises((ValueError, TypeError)):
        Ciudad(nombre)


@pytest.mark.parametrize("numero", [None, "", "   "])
def test_legajo_numero_invalido(numero):
    with pytest.raises((ValueError, TypeError)):
        Legajo(numero)


@pytest.mark.parametrize("numero", ["AR-123456", "ZZ-000000"])
def test_pasaporte_valido(numero):
    assert Pasaporte(numero).numero == numero


@pytest.mark.parametrize("numero", ["mal", "ar-123456", "AR-12345", "ARG-123456", "AR-1234567"])
def test_pasaporte_invalido(numero):
    with pytest.raises(ValueError):
        Pasaporte(numero)


def test_reserva_checkout_antes_de_checkin_falla():
    cliente = Cliente("Ana", "Gomez", ObraSocial.PAMI)
    hotel = Hotel("H")
    hab = hotel.crear_habitacion(101, "Doble")
    with pytest.raises(ValueError):
        Reserva(cliente, hab, date(2025, 1, 10), date(2025, 1, 5), Decimal("1"))


def test_reserva_requiere_campos_no_nulos():
    cliente = Cliente("Ana", "Gomez", ObraSocial.PAMI)
    hotel = Hotel("H")
    hab = hotel.crear_habitacion(101, "Doble")
    with pytest.raises(ValueError):
        Reserva(None, hab, date(2025, 1, 1), date(2025, 1, 2), Decimal("1"))
    with pytest.raises(ValueError):
        Reserva(cliente, None, date(2025, 1, 1), date(2025, 1, 2), Decimal("1"))
    with pytest.raises(ValueError):
        Reserva(cliente, hab, date(2025, 1, 1), date(2025, 1, 2), None)


# ----- B4: una reserva no puede ser de 0 noches -----

def test_reserva_checkout_igual_a_checkin_falla():
    cliente = Cliente("Ana", "Gomez", ObraSocial.PAMI)
    hab = Hotel("H").crear_habitacion(101, "Doble")
    with pytest.raises(ValueError):
        Reserva(cliente, hab, date(2025, 1, 10), date(2025, 1, 10), Decimal("1"))


# ----- B5: el precio debe ser positivo -----

@pytest.mark.parametrize("precio", [Decimal("0"), Decimal("-1"), Decimal("-5000.50")])
def test_reserva_precio_no_positivo_falla(precio):
    cliente = Cliente("Ana", "Gomez", ObraSocial.PAMI)
    hab = Hotel("H").crear_habitacion(101, "Doble")
    with pytest.raises(ValueError):
        Reserva(cliente, hab, date(2025, 1, 1), date(2025, 1, 5), precio)


# ----- B6: número de habitación único por hotel -----

def test_crear_habitacion_numero_duplicado_falla():
    hotel = Hotel("Sol Andino")
    hotel.crear_habitacion(101, "Doble")
    with pytest.raises(ValueError):
        hotel.crear_habitacion(101, "Suite")


def test_crear_habitacion_distinto_numero_ok():
    hotel = Hotel("Sol Andino")
    hotel.crear_habitacion(101, "Doble")
    hotel.crear_habitacion(102, "Suite")
    assert [h.numero for h in hotel.habitaciones] == [101, 102]


# ----- D9: las validaciones lanzan excepciones de dominio (subclases de ValueError) -----

def test_pasaporte_invalido_lanza_error_de_dominio():
    from entidades import DominioError, PasaporteInvalido

    with pytest.raises(PasaporteInvalido):
        Pasaporte("mal")
    # Compatibilidad: sigue siendo un ValueError.
    assert issubclass(PasaporteInvalido, DominioError)
    assert issubclass(DominioError, ValueError)


def test_reserva_invalida_lanza_error_de_dominio():
    from entidades import ReservaInvalida

    cliente = Cliente("Ana", "Gomez", ObraSocial.PAMI)
    hab = Hotel("H").crear_habitacion(101, "Doble")
    with pytest.raises(ReservaInvalida):
        Reserva(cliente, hab, date(2025, 1, 1), date(2025, 1, 5), Decimal("-1"))


def test_cliente_sin_obra_social_lanza_error_de_dominio():
    from entidades import ClienteInvalido, DominioError

    assert issubclass(ClienteInvalido, DominioError)
    with pytest.raises(ClienteInvalido):
        Cliente("Ana", "Gomez", None)


def test_empleado_sin_cargo_lanza_error_de_dominio():
    from entidades import DominioError, EmpleadoInvalido

    assert issubclass(EmpleadoInvalido, DominioError)
    with pytest.raises(EmpleadoInvalido):
        Empleado("Juan", "Perez", None)


def test_empleado_set_cargo_none_lanza_error_de_dominio():
    from entidades import EmpleadoInvalido

    empleado = Empleado("Juan", "Perez", Cargos.Gerente)
    with pytest.raises(EmpleadoInvalido):
        empleado.cargo = None
