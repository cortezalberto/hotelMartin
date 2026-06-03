"""Herencia: Persona abstracta, Cliente y Empleado son Personas."""
import pytest

from entidades import Cargos, Cliente, Empleado, ObraSocial, Persona


def test_persona_es_abstracta_no_instanciable():
    with pytest.raises(TypeError):
        Persona("Ana", "Gomez")


def test_cliente_es_una_persona():
    cliente = Cliente("Ana", "Gomez", ObraSocial.OSDE)
    assert isinstance(cliente, Persona)
    assert cliente.nombre == "Ana"
    assert cliente.apellido == "Gomez"


def test_empleado_es_una_persona():
    empleado = Empleado("Juan", "Perez", Cargos.Gerente)
    assert isinstance(empleado, Persona)
    assert empleado.nombre == "Juan"
    assert empleado.apellido == "Perez"
