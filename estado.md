# Diagramas de Estado UML — Reservas de Hotel

> Diagramas de estado en **Mermaid**, fieles al comportamiento del código de
> `entidades/`. Solo se modelan las entidades/vínculos que **realmente cambian de
> estado** ante eventos; las clases puramente estructurales (p. ej. `Pasaporte`,
> inmutable) no tienen ciclo de vida y no se incluyen.

## 1. Ciclo de vida de una `Reserva` (alta en dos fases)

La `Reserva` se **construye** (con validación de datos) y luego se **activa** con
`asignar()`, que la registra en el cliente y la habitación. Es el único objeto con un
ciclo de vida explícito en el modelo.

```mermaid
stateDiagram-v2
    direction LR

    [*] --> NoEnlazada : Reserva(cliente, habitacion, check_in, check_out, precio)<br/>[datos válidos]

    NoEnlazada --> Activa : asignar()<br/>[sin solapamiento]
    NoEnlazada --> NoEnlazada : asignar()<br/>[fechas solapadas] / ReservaInvalida
    Activa --> Activa : asignar()<br/>[idempotente, no duplica]

    note right of NoEnlazada
        Construida y válida, pero todavía
        NO figura en cliente.reservas
        ni en habitacion.reservas.
    end note

    note right of Activa
        Registrada en ambos extremos
        (cliente y habitación).
        El modelo no admite cancelar
        ni eliminar: estado final.
    end note
```

> **Nota sobre la construcción:** si los datos son inválidos (campo nulo, `check_out`
> no posterior al `check_in`, o precio no positivo), el constructor lanza
> `ReservaInvalida` y **el objeto nunca llega a existir** — por eso no hay un estado
> "Rechazada": directamente no se crea la reserva.

## 2. Vínculo `Empleado` ↔ `Legajo` (1-1 bidireccional)

Estado del legajo respecto de su empleado. La sincronización se mantiene desde **ambos**
lados (asignar desde el empleado o desde el legajo produce el mismo resultado).

```mermaid
stateDiagram-v2
    direction LR

    [*] --> SinEmpleado : Legajo(numero)

    SinEmpleado --> ConEmpleado : empleado = e<br/>(o empleado.legajo = l)
    ConEmpleado --> ConEmpleado : reasignar a otro empleado<br/>[desvincula al anterior]
    ConEmpleado --> SinEmpleado : empleado = None

    note right of ConEmpleado
        legajo.empleado y empleado.legajo
        se conocen mutuamente; reasignar
        desde cualquier lado limpia el
        enlace anterior (sin colgados).
    end note
```

## 3. Vínculo `Hotel` respecto de `Ciudad` (agregación)

Un hotel puede no tener ciudad, pertenecer a una, o mudarse a otra (agregación débil).

```mermaid
stateDiagram-v2
    direction LR

    [*] --> SinCiudad : Hotel(nombre)

    SinCiudad --> EnCiudad : ciudad.agregar_hotel(h)<br/>(o hotel.ciudad = c)
    EnCiudad --> EnCiudad : mudar a otra ciudad<br/>[se quita de la anterior]

    note right of EnCiudad
        La mutación ocurre en un único
        punto (setter Hotel.ciudad), que
        coordina ambos extremos.
    end note
```

---

### Notas de alcance (en sincronía con el código)

- **`Reserva`** es el único objeto con ciclo de vida de dos fases; una vez **Activa**,
  no hay transición de salida (no existe cancelar/eliminar en el modelo).
- Los **vínculos** `Empleado–Legajo` y `Hotel–Ciudad` tienen estados de
  "vinculado / no vinculado" porque sus setters permiten asignar, reasignar y
  (en el legajo) desvincular.
- `Cliente`–`Pasaporte` también admite "con/sin pasaporte", pero es trivial
  (asignación unidireccional sin sincronización ni desvinculación gestionada);
  por eso no se diagrama aparte.
