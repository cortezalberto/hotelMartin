# Reglas de Negocio — Reservas de Hotel

> Catálogo de reglas **en sincronía con el código** de `entidades/`. Cada regla indica
> dónde se aplica, qué excepción lanza (si corresponde) y el test que la verifica. Todas
> las excepciones de dominio heredan de `ValueError` (ver `errores.py`). Al final se listan
> las **no-reglas**: cosas que el modelo deliberadamente NO restringe.

## 1. Datos obligatorios y formatos

| ID | Regla | Dónde | Excepción | Test |
|----|-------|-------|-----------|------|
| RN-01 | El nombre y el apellido de una persona no pueden ser nulos ni estar vacíos | `Persona.__init__` (vía `exigir_texto`) | `DominioError` | `test_persona_nombre_invalido` |
| RN-02 | Un cliente debe tener obra social (`ObraSocial`) | `Cliente.__init__` | `ClienteInvalido` | `test_cliente_requiere_obra_social`, `test_cliente_sin_obra_social_lanza_error_de_dominio` |
| RN-03 | Un empleado debe tener cargo (`Cargos`), también al actualizarlo | `Empleado.__init__` y setter `cargo` | `EmpleadoInvalido` | `test_empleado_requiere_cargo`, `test_empleado_set_cargo_none_falla`, `test_empleado_sin_cargo_lanza_error_de_dominio`, `test_empleado_set_cargo_none_lanza_error_de_dominio` |
| RN-04 | El número de legajo no puede ser nulo ni estar vacío | `Legajo.__init__` (vía `exigir_texto`) | `DominioError` | `test_legajo_numero_invalido` |
| RN-05 | El número de pasaporte debe cumplir el formato `XX-123456` (2 mayúsculas, guion, 6 dígitos) | `Pasaporte.__init__` | `PasaporteInvalido` | `test_pasaporte_valido`, `test_pasaporte_invalido`, `test_pasaporte_invalido_lanza_error_de_dominio` |
| RN-06 | El nombre de un hotel no puede ser nulo ni estar vacío | `Hotel.__init__` (vía `exigir_texto`) | `DominioError` | `test_hotel_nombre_invalido` |
| RN-07 | El nombre de una ciudad no puede ser nulo ni estar vacío | `Ciudad.__init__` (vía `exigir_texto`) | `DominioError` | `test_ciudad_nombre_invalido` |

## 2. Reglas de las reservas

| ID | Regla | Dónde | Excepción | Test |
|----|-------|-------|-----------|------|
| RN-08 | Una reserva requiere cliente, habitación, check-in, check-out y precio no nulos | `Reserva.__init__` | `ReservaInvalida` | `test_reserva_requiere_campos_no_nulos` |
| RN-09 | El check-out debe ser **posterior** al check-in (mínimo 1 noche; no se permiten 0 noches) | `Reserva.__init__` | `ReservaInvalida` | `test_reserva_checkout_antes_de_checkin_falla`, `test_reserva_checkout_igual_a_checkin_falla` |
| RN-10 | El precio debe ser **positivo** (`> 0`) | `Reserva.__init__` | `ReservaInvalida` | `test_reserva_precio_no_positivo_falla`, `test_reserva_invalida_lanza_error_de_dominio` |
| RN-11 | Una habitación no puede tener dos reservas con fechas **solapadas** (sin doble booking) | `Reserva.asignar` | `ReservaInvalida` | `test_reservas_solapadas_en_misma_habitacion_fallan` |
| RN-12 | Reservas **consecutivas** (check-out de una = check-in de la otra) son válidas: el check-out es exclusivo | `Reserva._se_solapa_con` | — | `test_reservas_consecutivas_no_solapan` |
| RN-13 | La reserva se activa en **dos fases**: recién construida no está enlazada; `asignar()` la registra en cliente y habitación | `Reserva.asignar` | — | `test_reserva_recien_creada_no_esta_enlazada`, `test_asignar_enlaza_ambos_extremos` |
| RN-14 | Activar la misma reserva más de una vez es idempotente (no duplica) | `Reserva.asignar` | — | `test_asignar_no_duplica`, `test_reasignar_la_misma_reserva_no_se_considera_solape` |
| RN-15 | Dos reservas con igual cliente, habitación y fechas son **iguales aunque difiera el precio** | `Reserva.__eq__` / `__hash__` | — | `test_igualdad_ignora_el_precio`, `test_reservas_distintas_por_fecha` |

## 3. Relaciones e integridad

| ID | Regla | Dónde | Excepción | Test |
|----|-------|-------|-----------|------|
| RN-16 | Un hotel no puede tener dos habitaciones con el mismo número | `Hotel.crear_habitacion` | `HotelInvalido` | `test_crear_habitacion_numero_duplicado_falla`, `test_crear_habitacion_distinto_numero_ok` |
| RN-17 | Una habitación se crea **dentro** de un hotel y queda enlazada en ambos sentidos (composición) | `Hotel.crear_habitacion` | — | `test_crear_habitacion_la_enlaza_al_hotel` |
| RN-18 | Agregar un hotel a una ciudad enlaza ambos extremos; agregar el mismo no lo duplica | `Ciudad.agregar_hotel` | — | `test_agregar_hotel_enlaza_ambos_extremos`, `test_agregar_hotel_no_duplica` |
| RN-19 | Mover un hotel a otra ciudad lo quita de la anterior (agregación; un único punto de mutación) | setter `Hotel.ciudad` | — | `test_mover_hotel_de_ciudad_limpia_la_anterior` |
| RN-20 | Agregar el mismo empleado a un hotel no lo duplica (1-N unidireccional) | `Hotel.agregar_empleado` | — | `test_agregar_empleado_no_duplica` |
| RN-21 | Empleado y legajo se sincronizan desde **ambos** lados; reasignar desvincula al anterior sin dejar referencias colgadas | setters `Empleado.legajo` / `Legajo.empleado` | — | `test_empleado_legajo_sincroniza_ambos_lados`, `test_setear_desde_el_legajo_tambien_sincroniza`, `test_reasignar_legajo_desvincula_el_anterior`, `test_reasignar_empleado_desde_el_legajo_desvincula_el_anterior`, `test_desvincular_empleado_desde_el_legajo` |
| RN-22 | Un cliente puede tener pasaporte o no (cardinalidad 0..1, unidireccional) | `Cliente` (`pasaporte` por defecto `None`) | — | `test_cliente_sin_pasaporte_por_defecto`, `test_cliente_con_pasaporte` |

## 4. Inmutabilidad y encapsulamiento

| ID | Regla | Dónde | Test |
|----|-------|-------|------|
| RN-23 | Los getters de colecciones devuelven **copias de solo lectura** (no se puede mutar el estado interno desde afuera) | `Ciudad.hoteles`, `Hotel.habitaciones`, `Cliente.reservas`, `Habitacion.reservas` | `test_hoteles_es_solo_lectura`, `test_habitaciones_es_solo_lectura`, `test_reservas_son_solo_lectura` |
| RN-24 | `Pasaporte` es inmutable (solo expone su número) y `Reserva` es inmutable por convención (sin setters) | `Pasaporte`, `Reserva` | — (cubierto indirectamente) |

## No-reglas (lo que el modelo NO restringe — en sincronía con el código)

Para evitar suponer reglas inexistentes:

- **El setter de pasaporte no valida**: el formato se controla únicamente al **construir**
  `Pasaporte`. Asignar cualquier valor a `cliente.pasaporte` no es rechazado por el cliente.
- **No hay cancelación ni baja**: no se pueden eliminar reservas, ni quitar habitaciones o
  empleados de un hotel.
- **No se puede modificar** una reserva ya creada (es inmutable por convención).
- **No hay control de disponibilidad** por fecha más allá del solapamiento que se valida al
  momento de `asignar()` (RN-11).
- **No hay reglas de pago, facturación ni cupos**.

---

> Las reglas de validación están detalladas como flujos en [`casos.md`](casos.md) y como
> criterios de aceptación en [`usuario.md`](usuario.md). La verificación de que estos
> tests existen está automatizada en `tests/test_sincronia_docs.py`.
