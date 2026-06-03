"""Relaciones del dominio: agregación, composición, 1-1 bidireccional, etc."""
from entidades import (
    Cargos,
    Ciudad,
    Cliente,
    Empleado,
    Hotel,
    Legajo,
    ObraSocial,
    Pasaporte,
)


# ----- Ciudad <-> Hotel (agregación, 1-N bidireccional) -----

def test_agregar_hotel_enlaza_ambos_extremos():
    ciudad = Ciudad("Mendoza")
    hotel = Hotel("Sol Andino")
    ciudad.agregar_hotel(hotel)
    assert hotel in ciudad.hoteles
    assert hotel.ciudad is ciudad


def test_agregar_hotel_no_duplica():
    # Regresión del bug del original Java (doble alta del mismo hotel).
    ciudad = Ciudad("Mendoza")
    hotel = Hotel("Sol Andino")
    ciudad.agregar_hotel(hotel)
    ciudad.agregar_hotel(hotel)
    assert ciudad.hoteles.count(hotel) == 1
    assert len(ciudad.hoteles) == 1


def test_mover_hotel_de_ciudad_limpia_la_anterior():
    a, b = Ciudad("A"), Ciudad("B")
    hotel = Hotel("H")
    a.agregar_hotel(hotel)
    b.agregar_hotel(hotel)
    assert hotel not in a.hoteles
    assert hotel in b.hoteles
    assert hotel.ciudad is b


def test_hoteles_es_solo_lectura():
    ciudad = Ciudad("Mendoza")
    ciudad.agregar_hotel(Hotel("H"))
    ciudad.hoteles.append("basura")
    assert "basura" not in ciudad.hoteles
    assert len(ciudad.hoteles) == 1


# ----- Hotel -> Habitacion (composición, 1-N bidireccional) -----

def test_crear_habitacion_la_enlaza_al_hotel():
    hotel = Hotel("Sol Andino")
    hab = hotel.crear_habitacion(101, "Doble")
    assert hab in hotel.habitaciones
    assert hab.hotel is hotel
    assert hab.numero == 101
    assert hab.tipo == "Doble"


def test_habitaciones_es_solo_lectura():
    hotel = Hotel("Sol Andino")
    hotel.crear_habitacion(101, "Doble")
    hotel.habitaciones.append("basura")
    assert len(hotel.habitaciones) == 1


# ----- Hotel -> Empleado (1-N unidireccional) -----

def test_agregar_empleado_no_duplica():
    hotel = Hotel("Sol Andino")
    empleado = Empleado("Juan", "Perez", Cargos.Gerente)
    hotel.agregar_empleado(empleado)
    hotel.agregar_empleado(empleado)
    assert hotel.empleados.count(empleado) == 1


# ----- Empleado <-> Legajo (1-1 bidireccional) -----

def test_empleado_legajo_sincroniza_ambos_lados():
    empleado = Empleado("Juan", "Perez", Cargos.Gerente)
    legajo = Legajo("LEG-001")
    empleado.legajo = legajo
    assert empleado.legajo is legajo
    assert legajo.empleado is empleado


def test_setear_desde_el_legajo_tambien_sincroniza():
    empleado = Empleado("Juan", "Perez", Cargos.Gerente)
    legajo = Legajo("LEG-001")
    legajo.empleado = empleado
    assert empleado.legajo is legajo
    assert legajo.empleado is empleado


def test_reasignar_legajo_desvincula_el_anterior():
    empleado = Empleado("Juan", "Perez", Cargos.Gerente)
    legajo1 = Legajo("LEG-001")
    legajo2 = Legajo("LEG-002")
    empleado.legajo = legajo1
    empleado.legajo = legajo2
    assert empleado.legajo is legajo2
    assert legajo2.empleado is empleado
    assert legajo1.empleado is None


def test_reasignar_empleado_desde_el_legajo_desvincula_el_anterior():
    # Simétrico al anterior, pero mutando DESDE el lado del Legajo.
    # El empleado anterior NO debe quedar apuntando a un legajo que ya no es suyo.
    legajo = Legajo("LEG-001")
    emp1 = Empleado("Juan", "Perez", Cargos.Gerente)
    emp2 = Empleado("Ana", "Gomez", Cargos.Conserje)
    legajo.empleado = emp1
    legajo.empleado = emp2
    assert legajo.empleado is emp2
    assert emp2.legajo is legajo
    assert emp1.legajo is None


def test_desvincular_empleado_desde_el_legajo():
    # Setear empleado=None desde el legajo limpia ambos extremos.
    legajo = Legajo("LEG-001")
    empleado = Empleado("Juan", "Perez", Cargos.Gerente)
    legajo.empleado = empleado
    legajo.empleado = None
    assert legajo.empleado is None
    assert empleado.legajo is None


# ----- Cliente -> Pasaporte (1-1 unidireccional, opcional) -----

def test_cliente_sin_pasaporte_por_defecto():
    cliente = Cliente("Ana", "Gomez", ObraSocial.OSDE)
    assert cliente.pasaporte is None


def test_cliente_con_pasaporte():
    cliente = Cliente("Ana", "Gomez", ObraSocial.OSDE)
    pasaporte = Pasaporte("AR-123456")
    cliente.pasaporte = pasaporte
    assert cliente.pasaporte is pasaporte
