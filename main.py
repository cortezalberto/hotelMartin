from datetime import date
from decimal import Decimal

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


def main() -> None:
    # Crear ciudades
    mendoza = Ciudad("Mendoza")
    san_juan = Ciudad("San Juan")

    # Crear hoteles
    hotel_sol_andino = Hotel("Sol Andino")
    hotel_cordillera = Hotel("Cordillera Suites")
    hotel_oeste = Hotel("Oeste")

    # Asignar hoteles a ciudades
    mendoza.agregar_hotel(hotel_sol_andino)
    mendoza.agregar_hotel(hotel_cordillera)
    san_juan.agregar_hotel(hotel_oeste)

    # Crear habitaciones
    hab101 = hotel_sol_andino.crear_habitacion(101, "Doble")
    hab102 = hotel_sol_andino.crear_habitacion(102, "Suite")
    hab201 = hotel_cordillera.crear_habitacion(201, "Doble")
    hab301 = hotel_oeste.crear_habitacion(301, "Suite")

    # Crear cliente y asignar pasaporte y obra social
    cliente1 = Cliente("Ana", "Gomez", ObraSocial.OSDE)
    cliente1.pasaporte = Pasaporte("AR-123456")

    # Crear reservas
    reserva1 = Reserva(
        cliente1, hab101, date(2025, 9, 10), date(2025, 9, 15), Decimal("250000.00")
    )
    reserva1.asignar()
    reserva2 = Reserva(
        cliente1, hab102, date(2025, 12, 1), date(2025, 12, 3), Decimal("180000.00")
    )
    reserva2.asignar()

    # Crear empleado y asignar legajo
    empleado_juan = Empleado("Juan", "Perez", Cargos.Gerente)
    legajo_juan = Legajo("LEG-001")
    empleado_juan.legajo = legajo_juan
    hotel_sol_andino.agregar_empleado(empleado_juan)

    # Imprimir datos
    print("----- Datos de las Ciudades -----")
    print(mendoza)
    print(san_juan)

    print("\n----- Hoteles en Mendoza -----")
    for h in mendoza.hoteles:
        print(h)
        for hab in h.habitaciones:
            print("  " + str(hab))

    print("\n----- Cliente y Reservas -----")
    print(cliente1)
    for r in cliente1.reservas:
        print(r)

    print("\n----- Empleado y Legajo -----")
    print(empleado_juan)
    print(legajo_juan)

    print("\n----- Reservas en Habitaciones -----")
    for hab in [hab101, hab102, hab201, hab301]:
        print(hab)
        for r in hab.reservas:
            print("  " + str(r))


if __name__ == "__main__":
    main()
