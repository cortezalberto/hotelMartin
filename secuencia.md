# Diagramas de Secuencia UML — Reservas de Hotel

> Diagramas de secuencia en **Mermaid**, fieles a las llamadas reales entre objetos de
> `entidades/`. Cada interacción corresponde a métodos que existen en el código.

## 1. Crear y activar una reserva (CU-09)

Refleja `Reserva.__init__` (validación) seguido de `Reserva.asignar()`, que verifica
solapamiento contra las reservas de la habitación y luego registra en ambos extremos.

```mermaid
sequenceDiagram
    actor Recep as Recepcionista
    participant Res as Reserva
    participant C as Cliente
    participant H as Habitacion

    Recep->>Res: Reserva(cliente, habitacion, check_in, check_out, precio)
    activate Res
    Note over Res: valida datos<br/>(no nulos, check_out > check_in, precio > 0)
    alt datos inválidos
        Res-->>Recep: raise ReservaInvalida
    else datos válidos
        Res-->>Recep: instancia (estado NoEnlazada)
    end
    deactivate Res

    Recep->>Res: asignar()
    activate Res
    Res->>H: reservas (getter)
    H-->>Res: copia de la lista de reservas
    Note over Res: _se_solapa_con() por cada reserva existente
    alt fechas solapadas
        Res-->>Recep: raise ReservaInvalida (no se registra)
    else sin solapamiento
        Res->>C: agregar_reserva(self)
        Res->>H: agregar_reserva(self)
        Res-->>Recep: reserva Activa (enlazada en ambos extremos)
    end
    deactivate Res
```

## 2. Asignar un legajo a un empleado (CU-05 · 1-1 bidireccional)

Refleja el setter `Empleado.legajo`, que delega en el setter `Legajo.empleado`. La guarda
de identidad (`is not`) corta la recursión mutua entre ambos setters.

```mermaid
sequenceDiagram
    actor Admin as Administrador
    participant E as Empleado
    participant L as Legajo

    Admin->>E: legajo = l
    activate E
    Note over E: self._legajo is not l ?
    opt tenía un legajo anterior
        E->>E: legajo_anterior.empleado = None
    end
    E->>E: self._legajo = l
    E->>L: empleado = self
    activate L
    L->>L: self._empleado = e
    Note over L: e.legajo is self → ya sincronizado,<br/>la guarda corta la recursión
    L-->>E: (sin rebote)
    deactivate L
    E-->>Admin: empleado y legajo enlazados
    deactivate E
```

## 3. Agregar / mover un hotel a una ciudad (CU-02 / CU-03 · agregación)

Refleja `Ciudad.agregar_hotel`, que delega en el setter `Hotel.ciudad`; ese setter es el
único punto que coordina ambos extremos vía `Ciudad._vincular_hotel` / `_desvincular_hotel`.

```mermaid
sequenceDiagram
    actor Admin as Administrador
    participant Cd as Ciudad (destino)
    participant Ht as Hotel
    participant Co as Ciudad (origen)

    Admin->>Cd: agregar_hotel(hotel)
    activate Cd
    Note over Cd: hotel not in self._hoteles ?
    Cd->>Ht: ciudad = self
    activate Ht
    opt el hotel ya estaba en otra ciudad
        Ht->>Co: _desvincular_hotel(self)
    end
    Ht->>Ht: self._ciudad = ciudad_destino
    Ht->>Cd: _vincular_hotel(self)
    Ht-->>Cd: enlazado
    deactivate Ht
    Cd-->>Admin: hotel en la ciudad destino
    deactivate Cd
```

## 4. Crear una habitación en un hotel (CU-04 · composición)

```mermaid
sequenceDiagram
    actor Admin as Administrador
    participant Ht as Hotel
    participant Hab as Habitacion

    Admin->>Ht: crear_habitacion(numero, tipo)
    activate Ht
    Note over Ht: ¿ya existe ese número?
    alt número duplicado
        Ht-->>Admin: raise HotelInvalido
    else número libre
        Ht->>Hab: Habitacion(numero, tipo, self)
        Ht->>Ht: self._habitaciones.append(habitacion)
        Ht-->>Admin: habitación creada y enlazada
    end
    deactivate Ht
```
