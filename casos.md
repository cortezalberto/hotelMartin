# Casos de Uso — Reservas de Hotel

> **En sincronía con el código.** Cada flujo principal corresponde a métodos reales
> del paquete `entidades/`, y cada flujo de excepción a una validación que el modelo
> efectivamente aplica (con su excepción de dominio y el test que la verifica).
>
> El proyecto es un **modelo de dominio educativo** sin UI ni persistencia, así que
> los "actores" son conceptuales y la interacción se ejerce construyendo y vinculando
> objetos. Las excepciones de dominio (`DominioError` y subclases) heredan de
> `ValueError`.

## Actores

- **Administrador**: gestiona la estructura — ciudades, hoteles, habitaciones y empleados.
- **Recepcionista**: gestiona clientes, su documentación y las reservas.

(En el código no hay distinción de permisos; los roles son una guía de lectura.)

## Diagrama de casos de uso (texto)

```
                 ┌─────────────────────────────────────────────┐
                 │            Sistema de Reservas               │
                 │                                              │
  Administrador ─┤  CU-01 Registrar ciudad                      │
        │        │  CU-02 Registrar hotel en ciudad             │
        │        │  CU-03 Mover hotel de ciudad                 │
        ├────────┤  CU-04 Crear habitación en hotel             │
        │        │  CU-05 Registrar empleado con legajo         │
        └────────┤  CU-06 Asignar empleado a hotel              │
                 │                                              │
  Recepcionista ─┤  CU-07 Registrar cliente                     │
        │        │  CU-08 Asignar pasaporte a cliente           │
        └────────┤  CU-09 Crear y activar una reserva           │
                 └─────────────────────────────────────────────┘
```

---

## CU-01 · Registrar una ciudad
- **Actor principal:** Administrador
- **Precondiciones:** ninguna.
- **Flujo principal:**
  1. El actor crea una `Ciudad` con un nombre.
  2. El sistema valida el nombre y la deja lista para alojar hoteles.
- **Flujos de excepción:**
  - 1a. Nombre nulo o vacío → `DominioError` (vía `exigir_texto`). *(test_ciudad_nombre_invalido)*
- **Postcondiciones:** existe una ciudad sin hoteles (`ciudad.hoteles == []`).

## CU-02 · Registrar un hotel en una ciudad
- **Actor principal:** Administrador
- **Precondiciones:** la ciudad existe (CU-01).
- **Flujo principal:**
  1. El actor crea un `Hotel` con un nombre.
  2. El actor invoca `ciudad.agregar_hotel(hotel)`.
  3. El sistema enlaza ambos extremos: el hotel queda en la lista de la ciudad y `hotel.ciudad` apunta a ella (agregación, 1-N bidireccional). *(test_agregar_hotel_enlaza_ambos_extremos)*
- **Flujos de excepción:**
  - 1a. Nombre de hotel nulo o vacío → `DominioError`. *(test_hotel_nombre_invalido)*
  - 2a. Hotel ya presente en la ciudad → no se duplica (operación idempotente). *(test_agregar_hotel_no_duplica)*
- **Postcondiciones:** el hotel pertenece a la ciudad; la lista expuesta es de solo lectura. *(test_hoteles_es_solo_lectura)*

## CU-03 · Mover un hotel de una ciudad a otra
- **Actor principal:** Administrador
- **Precondiciones:** el hotel pertenece a una ciudad de origen.
- **Flujo principal:**
  1. El actor invoca `ciudad_destino.agregar_hotel(hotel)`.
  2. El sistema desvincula el hotel de la ciudad de origen y lo vincula a la de destino (la mutación ocurre en un único punto: el setter `Hotel.ciudad`, que delega en `Ciudad._vincular_hotel`/`_desvincular_hotel`).
- **Postcondiciones:** el hotel ya no figura en la ciudad de origen y sí en la de destino; `hotel.ciudad` apunta al destino. *(test_mover_hotel_de_ciudad_limpia_la_anterior)*

## CU-04 · Crear una habitación en un hotel
- **Actor principal:** Administrador
- **Precondiciones:** el hotel existe (CU-02).
- **Flujo principal:**
  1. El actor invoca `hotel.crear_habitacion(numero, tipo)`.
  2. El sistema crea la habitación **dentro** del hotel (composición) y la enlaza en ambos sentidos (`hab.hotel` y `hotel.habitaciones`). *(test_crear_habitacion_la_enlaza_al_hotel)*
- **Flujos de excepción:**
  - 1a. Ya existe una habitación con ese número en el hotel → `HotelInvalido`. *(test_crear_habitacion_numero_duplicado_falla)*
- **Postcondiciones:** la habitación existe asociada al hotel; la lista de habitaciones es de solo lectura. *(test_habitaciones_es_solo_lectura, test_crear_habitacion_distinto_numero_ok)*

## CU-05 · Registrar un empleado con su legajo
- **Actor principal:** Administrador
- **Precondiciones:** ninguna.
- **Flujo principal:**
  1. El actor crea un `Empleado` con nombre, apellido y un `Cargos`.
  2. El actor crea un `Legajo` con su número y lo asigna (`empleado.legajo = legajo`).
  3. El sistema sincroniza ambos extremos: `empleado.legajo` y `legajo.empleado` se conocen mutuamente (1-1 bidireccional). *(test_empleado_legajo_sincroniza_ambos_lados, test_setear_desde_el_legajo_tambien_sincroniza)*
- **Flujos de excepción:**
  - 1a. Nombre/apellido inválidos → `DominioError`. *(test_persona_nombre_invalido)*
  - 1b. Cargo nulo → `EmpleadoInvalido`. *(test_empleado_requiere_cargo, test_empleado_sin_cargo_lanza_error_de_dominio, test_empleado_set_cargo_none_lanza_error_de_dominio)*
  - 2a. Número de legajo nulo o vacío → `DominioError`. *(test_legajo_numero_invalido)*
- **Flujo alternativo — reasignación:**
  - Si el empleado (o el legajo) ya estaba vinculado, asignar uno nuevo **desvincula al anterior desde ambos lados**, sin dejar referencias colgadas. *(test_reasignar_legajo_desvincula_el_anterior, test_reasignar_empleado_desde_el_legajo_desvincula_el_anterior, test_desvincular_empleado_desde_el_legajo)*
- **Postcondiciones:** empleado y legajo enlazados de forma consistente.

## CU-06 · Asignar un empleado a un hotel
- **Actor principal:** Administrador
- **Precondiciones:** existen el hotel (CU-02) y el empleado (CU-05).
- **Flujo principal:**
  1. El actor invoca `hotel.agregar_empleado(empleado)`.
  2. El sistema agrega el empleado a la lista del hotel (1-N unidireccional: el empleado no conoce a su hotel).
- **Flujos de excepción:**
  - 1a. El empleado ya estaba asignado → no se duplica. *(test_agregar_empleado_no_duplica)*
- **Postcondiciones:** el empleado figura en `hotel.empleados`.

## CU-07 · Registrar un cliente
- **Actor principal:** Recepcionista
- **Precondiciones:** ninguna.
- **Flujo principal:**
  1. El actor crea un `Cliente` con nombre, apellido y una `ObraSocial`.
  2. El sistema lo deja listo, sin pasaporte y sin reservas.
- **Flujos de excepción:**
  - 1a. Nombre/apellido inválidos → `DominioError`. *(test_persona_nombre_invalido)*
  - 1b. Obra social nula → `ClienteInvalido`. *(test_cliente_requiere_obra_social, test_cliente_sin_obra_social_lanza_error_de_dominio)*
- **Postcondiciones:** cliente sin pasaporte (`pasaporte is None`) ni reservas. *(test_cliente_sin_pasaporte_por_defecto)*

## CU-08 · Asignar un pasaporte a un cliente
- **Actor principal:** Recepcionista
- **Precondiciones:** el cliente existe (CU-07).
- **Flujo principal:**
  1. El actor crea un `Pasaporte` con un número.
  2. El sistema valida el formato `XX-123456` al construirlo. *(test_pasaporte_valido)*
  3. El actor lo asigna (`cliente.pasaporte = pasaporte`) — relación unidireccional. *(test_cliente_con_pasaporte)*
- **Flujos de excepción:**
  - 2a. Formato inválido → `PasaporteInvalido`. *(test_pasaporte_invalido, test_pasaporte_invalido_lanza_error_de_dominio)*
- **Postcondiciones:** el cliente conoce su pasaporte; el pasaporte no referencia al cliente.
- **Nota de sincronía:** el setter de pasaporte **no** valida; la validación ocurre solo al construir `Pasaporte`. Asignar un valor no-pasaporte no es rechazado por el cliente.

## CU-09 · Crear y activar una reserva
- **Actor principal:** Recepcionista
- **Precondiciones:** existen el cliente (CU-07) y la habitación (CU-04).
- **Flujo principal:**
  1. El actor construye una `Reserva(cliente, habitacion, check_in, check_out, precio)`.
  2. El sistema valida los datos. En esta fase la reserva **existe pero no está enlazada**. *(test_reserva_recien_creada_no_esta_enlazada)*
  3. El actor invoca `reserva.asignar()`.
  4. El sistema verifica que no haya solapamiento con otras reservas de esa habitación y la registra en ambos extremos (cliente y habitación). *(test_asignar_enlaza_ambos_extremos)*
- **Flujos de excepción:**
  - 1a. Algún campo nulo → `ReservaInvalida`. *(test_reserva_requiere_campos_no_nulos)*
  - 1b. Check-out no posterior al check-in (incluye fechas iguales = 0 noches) → `ReservaInvalida`. *(test_reserva_checkout_antes_de_checkin_falla, test_reserva_checkout_igual_a_checkin_falla)*
  - 1c. Precio no positivo → `ReservaInvalida`. *(test_reserva_precio_no_positivo_falla, test_reserva_invalida_lanza_error_de_dominio)*
  - 4a. Las fechas **solapan** con otra reserva activa de la misma habitación → `ReservaInvalida`; la reserva conflictiva no queda registrada. *(test_reservas_solapadas_en_misma_habitacion_fallan)*
- **Flujos alternativos:**
  - 4b. Reservas **consecutivas** (check-out de una = check-in de la otra) son válidas: no solapan. *(test_reservas_consecutivas_no_solapan)*
  - 3a. Invocar `asignar()` dos veces sobre la misma reserva es idempotente: no duplica. *(test_asignar_no_duplica, test_reasignar_la_misma_reserva_no_se_considera_solape)*
- **Postcondiciones:** la reserva figura en `cliente.reservas` y en `habitacion.reservas` (ambas de solo lectura). Dos reservas con mismo cliente/habitación/fechas se consideran iguales aunque difiera el precio. *(test_reservas_son_solo_lectura, test_igualdad_ignora_el_precio, test_reservas_distintas_por_fecha)*

---

## Reglas de negocio transversales (aplican a varios CU)

| Regla | Excepción | Verificado por |
|-------|-----------|----------------|
| Texto obligatorio no vacío (nombres, números de legajo) | `DominioError` | varios `*_nombre_invalido`, `test_legajo_numero_invalido` |
| Formato de pasaporte `XX-123456` | `PasaporteInvalido` | `test_pasaporte_invalido` |
| Reserva: fechas y precio coherentes, sin solapamiento | `ReservaInvalida` | tests de `test_reserva.py` / `test_validaciones.py` |
| Número de habitación único por hotel | `HotelInvalido` | `test_crear_habitacion_numero_duplicado_falla` |
| Obra social del cliente obligatoria | `ClienteInvalido` | `test_cliente_sin_obra_social_lanza_error_de_dominio` |
| Cargo del empleado obligatorio | `EmpleadoInvalido` | `test_empleado_sin_cargo_lanza_error_de_dominio` |
| Listas expuestas inmutables (copias defensivas) | — | `*_es_solo_lectura` |

## Casos NO soportados (fuera de alcance, en sincronía con el código)

No existen como operación en el modelo actual:
- Cancelar/eliminar una reserva; modificar sus fechas o precio (inmutable por convención).
- Quitar una habitación de un hotel; dar de baja un empleado de un hotel.
- Consultar disponibilidad de habitaciones por fecha (solo se valida el solapamiento al asignar).
- Pagos, facturación, persistencia o interfaz de usuario/API.
