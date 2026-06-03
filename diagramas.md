# Diagramas UML — Reservas de Hotel

> Diagramas de clases en **Mermaid**, fieles al código de `entidades/`.
> Convención de visibilidad: `-` estado interno (atributos `_xxx`), `+` API pública
> (properties y métodos). Todas las entidades definen además `__str__` y `__repr__`
> (omitidos en los diagramas salvo donde tienen significado de dominio, como
> `Reserva.__eq__`/`__hash__`).

## 1. Diagrama de clases del dominio

```mermaid
classDiagram
    direction LR

    class Persona {
        <<abstract>>
        -str _nombre
        -str _apellido
        +str nombre
        +str apellido
    }

    class Cliente {
        -ObraSocial _obra_social
        -Pasaporte _pasaporte
        -List~Reserva~ _reservas
        +Pasaporte pasaporte
        +List~Reserva~ reservas
        +ObraSocial obra_social
        +agregar_reserva(reserva)
    }

    class Empleado {
        -Cargos _cargo
        -Legajo _legajo
        +Cargos cargo
        +Legajo legajo
    }

    class Pasaporte {
        -Pattern _PATRON
        -str _numero
        +str numero
    }

    class Legajo {
        -str _numero
        -Empleado _empleado
        +str numero
        +Empleado empleado
    }

    class Reserva {
        -Cliente _cliente
        -Habitacion _habitacion
        -date _check_in
        -date _check_out
        -Decimal _precio
        +Cliente cliente
        +Habitacion habitacion
        +date check_in
        +date check_out
        +Decimal precio
        +asignar()
        -_se_solapa_con(otra) bool
        +__eq__(other) bool
        +__hash__() int
    }

    class Habitacion {
        -int _numero
        -str _tipo
        -Hotel _hotel
        -List~Reserva~ _reservas
        +int numero
        +str tipo
        +Hotel hotel
        +List~Reserva~ reservas
        +agregar_reserva(reserva)
    }

    class Hotel {
        -str _nombre
        -Ciudad _ciudad
        -List~Habitacion~ _habitaciones
        -List~Empleado~ _empleados
        +str nombre
        +Ciudad ciudad
        +List~Habitacion~ habitaciones
        +List~Empleado~ empleados
        +crear_habitacion(numero, tipo) Habitacion
        +agregar_empleado(empleado)
    }

    class Ciudad {
        -str _nombre
        -List~Hotel~ _hoteles
        +str nombre
        +List~Hotel~ hoteles
        +agregar_hotel(hotel)
        -_vincular_hotel(hotel)
        -_desvincular_hotel(hotel)
    }

    Persona <|-- Cliente : herencia
    Persona <|-- Empleado : herencia

    Ciudad "1" o-- "0..*" Hotel : agregación (bidireccional)
    Hotel "1" *-- "0..*" Habitacion : composición (bidireccional)
    Hotel "1" --> "0..*" Empleado : emplea (unidireccional)

    Cliente "1" --> "0..1" Pasaporte : posee (unidireccional)
    Empleado "1" -- "1" Legajo : 1-1 (bidireccional)

    Cliente "1" -- "0..*" Reserva : realiza (bidireccional)
    Habitacion "1" -- "0..*" Reserva : recibe (bidireccional)
```

> `Reserva` es una **clase asociativa N-N** entre `Cliente` y `Habitacion`: vincula
> ambos lados y agrega atributos propios (`check_in`, `check_out`, `precio`). Mermaid no
> tiene notación nativa de clase asociativa; aquí se muestra como una clase conectada a
> los dos extremos con sus cardinalidades.

## 2. Enumeraciones

```mermaid
classDiagram
    direction LR

    class Cargos {
        <<enumeration>>
        Gerente
        Administrativo
        Conserje
    }

    class ObraSocial {
        <<enumeration>>
        OSDE
        PAMI
        SANCOR
    }

    class Empleado
    class Cliente

    Empleado "1" --> "1" Cargos : cargo
    Cliente "1" --> "1" ObraSocial : obra_social
```

## 3. Jerarquía de excepciones de dominio (`errores.py`)

```mermaid
classDiagram
    direction TB

    class ValueError {
        <<built-in>>
    }
    class DominioError
    class PasaporteInvalido
    class ReservaInvalida
    class HotelInvalido
    class ClienteInvalido
    class EmpleadoInvalido

    ValueError <|-- DominioError
    DominioError <|-- PasaporteInvalido
    DominioError <|-- ReservaInvalida
    DominioError <|-- HotelInvalido
    DominioError <|-- ClienteInvalido
    DominioError <|-- EmpleadoInvalido
```

> Todas las excepciones de dominio heredan de `DominioError`, que a su vez hereda de
> `ValueError`. Por eso capturar `ValueError` sigue funcionando en todo el código.

---

### Resumen de relaciones (referencia rápida)

| Relación | Tipo | Cardinalidad | Dirección |
|----------|------|--------------|-----------|
| `Persona` → `Cliente`/`Empleado` | Herencia | — | — |
| `Ciudad` ↔ `Hotel` | Agregación | 1 a 0..* | Bidireccional |
| `Hotel` ↔ `Habitacion` | Composición | 1 a 0..* | Bidireccional |
| `Hotel` → `Empleado` | Asociación | 1 a 0..* | Unidireccional |
| `Cliente` → `Pasaporte` | Asociación | 1 a 0..1 | Unidireccional |
| `Empleado` ↔ `Legajo` | Asociación | 1 a 1 | Bidireccional |
| `Cliente` ↔ `Reserva` ↔ `Habitacion` | Clase asociativa N-N | 1 a 0..* (cada lado) | Bidireccional |
| `Cliente` → `ObraSocial`, `Empleado` → `Cargos` | Asociación a enum | 1 a 1 | Unidireccional |
