# Historias de Usuario — Reservas de Hotel

> Estas historias están **en sincronía con el código**: cada criterio de aceptación
> describe una regla que el modelo de dominio (`entidades/`) realmente hace cumplir,
> y se referencia el test que la verifica. Lo que el código **no** implementa está
> listado al final, en *Fuera de alcance*, para no prometer lo que no existe.
>
> Nota de contexto: el proyecto es un **modelo de dominio educativo** (POO), sin UI
> ni persistencia. Los "roles" son conceptuales; la "acción" se ejerce construyendo
> y vinculando objetos del dominio.

---

## Épica 1 — Personas (clientes y empleados)

### HU-01 · Un cliente es una persona con datos válidos
**Como** sistema de reservas
**quiero** registrar clientes con nombre, apellido y obra social
**para** poder asociarles reservas y un pasaporte.

**Criterios de aceptación**
- `Cliente` hereda de `Persona` (relación "es-una"). → `test_cliente_es_una_persona`
- Nombre y apellido no pueden ser nulos ni estar vacíos/en blanco. → `test_persona_nombre_invalido`
- La obra social es **obligatoria** (enum `ObraSocial`: OSDE, PAMI, SANCOR). → `test_cliente_requiere_obra_social`
- `Persona` es abstracta: no se puede instanciar directamente. → `test_persona_es_abstracta_no_instanciable`

### HU-02 · Un empleado es una persona con un cargo
**Como** hotel
**quiero** registrar empleados con un cargo
**para** asignarles un legajo y vincularlos al hotel.

**Criterios de aceptación**
- `Empleado` hereda de `Persona`. → `test_empleado_es_una_persona`
- El cargo es **obligatorio** (enum `Cargos`: Gerente, Administrativo, Conserje). → `test_empleado_requiere_cargo`
- El cargo puede actualizarse, pero nunca a `None`. → `test_empleado_set_cargo_none_falla`

---

## Épica 2 — Documentación de personas

### HU-03 · Asignar un pasaporte a un cliente (opcional)
**Como** cliente
**quiero** poder tener un pasaporte con formato válido
**para** identificarme, aunque no sea obligatorio.

**Criterios de aceptación**
- Un cliente recién creado **no tiene** pasaporte (cardinalidad 0..1). → `test_cliente_sin_pasaporte_por_defecto`
- Se le puede asignar un pasaporte. → `test_cliente_con_pasaporte`
- El pasaporte solo se construye si cumple el formato `XX-123456` (2 mayúsculas, guion, 6 dígitos). → `test_pasaporte_valido`, `test_pasaporte_invalido`
- La relación es **unidireccional**: el cliente conoce su pasaporte, el pasaporte no conoce al cliente.

### HU-04 · Cada empleado tiene un legajo único (bidireccional)
**Como** hotel
**quiero** vincular un empleado con su legajo en ambos sentidos
**para** navegar de uno al otro sin inconsistencias.

**Criterios de aceptación**
- El número de legajo no puede ser nulo ni vacío. → `test_legajo_numero_invalido`
- Asignar el legajo al empleado sincroniza ambos extremos. → `test_empleado_legajo_sincroniza_ambos_lados`
- Asignar el empleado desde el legajo también sincroniza. → `test_setear_desde_el_legajo_tambien_sincroniza`
- **Reasignar desde cualquiera de los dos lados desvincula al socio anterior** (sin dejar referencias colgadas). → `test_reasignar_legajo_desvincula_el_anterior`, `test_reasignar_empleado_desde_el_legajo_desvincula_el_anterior`
- Desvincular con `None` limpia ambos extremos. → `test_desvincular_empleado_desde_el_legajo`

---

## Épica 3 — Geografía y alojamiento

### HU-05 · Registrar ciudades y sus hoteles (agregación)
**Como** sistema
**quiero** que una ciudad agrupe varios hoteles
**para** ubicarlos geográficamente, sin que dependan de la ciudad para existir.

**Criterios de aceptación**
- El nombre de la ciudad no puede ser nulo ni vacío. → `test_ciudad_nombre_invalido`
- Agregar un hotel a una ciudad enlaza ambos extremos. → `test_agregar_hotel_enlaza_ambos_extremos`
- Agregar el mismo hotel dos veces no lo duplica. → `test_agregar_hotel_no_duplica`
- La lista de hoteles es de **solo lectura** desde afuera. → `test_hoteles_es_solo_lectura`

### HU-06 · Mover un hotel de una ciudad a otra
**Como** administrador
**quiero** reubicar un hotel en otra ciudad
**para** reflejar cambios sin recrearlo (agregación débil).

**Criterios de aceptación**
- Al agregar el hotel a una nueva ciudad, se quita de la anterior. → `test_mover_hotel_de_ciudad_limpia_la_anterior`
- El hotel apunta siempre a su ciudad actual.

### HU-07 · Crear habitaciones dentro de un hotel (composición)
**Como** hotel
**quiero** crear habitaciones que solo existen dentro de mí
**para** modelar la composición fuerte hotel–habitación.

**Criterios de aceptación**
- Las habitaciones se crean vía `Hotel.crear_habitacion(numero, tipo)` y quedan enlazadas al hotel. → `test_crear_habitacion_la_enlaza_al_hotel`
- El **número de habitación es único dentro del hotel**: crear una repetida falla. → `test_crear_habitacion_numero_duplicado_falla`, `test_crear_habitacion_distinto_numero_ok`
- La lista de habitaciones es de solo lectura desde afuera. → `test_habitaciones_es_solo_lectura`

### HU-08 · Asignar empleados a un hotel (unidireccional)
**Como** hotel
**quiero** tener una lista de empleados
**para** saber quiénes trabajan ahí, sin que el empleado dependa del hotel.

**Criterios de aceptación**
- Un hotel puede tener muchos empleados; agregar el mismo no lo duplica. → `test_agregar_empleado_no_duplica`
- La relación es **unidireccional**: el empleado no conoce a su hotel.

---

## Épica 4 — Reservas (núcleo del dominio)

### HU-09 · Crear una reserva válida
**Como** cliente
**quiero** reservar una habitación para un rango de fechas a un precio
**para** asegurar mi estadía.

**Criterios de aceptación**
- La reserva exige cliente, habitación, check-in, check-out y precio no nulos. → `test_reserva_requiere_campos_no_nulos`
- El **check-out debe ser posterior al check-in** (mínimo 1 noche; no se permite 0 noches). → `test_reserva_checkout_antes_de_checkin_falla`, `test_reserva_checkout_igual_a_checkin_falla`
- El **precio debe ser positivo** (`> 0`). → `test_reserva_precio_no_positivo_falla`

### HU-10 · Activar la reserva (alta en dos fases)
**Como** sistema
**quiero** construir la reserva y luego activarla explícitamente
**para** controlar cuándo queda enlazada al cliente y a la habitación.

**Criterios de aceptación**
- Una reserva recién construida **existe pero no está enlazada** (no figura en cliente ni habitación). → `test_reserva_recien_creada_no_esta_enlazada`
- Llamar a `asignar()` la registra en **ambos extremos** (cliente y habitación). → `test_asignar_enlaza_ambos_extremos`
- Llamar `asignar()` dos veces no duplica la reserva. → `test_asignar_no_duplica`

### HU-11 · Evitar el doble booking
**Como** hotel
**quiero** rechazar dos reservas que se pisan en la misma habitación
**para** no vender la misma habitación dos veces.

**Criterios de aceptación**
- Activar una reserva cuyas fechas **solapan** con otra ya activa en esa habitación falla, y la reserva conflictiva no queda registrada. → `test_reservas_solapadas_en_misma_habitacion_fallan`
- Reservas **consecutivas** (check-out de una = check-in de la otra) **no** solapan: el día de salida la habitación se libera. → `test_reservas_consecutivas_no_solapan`
- Reasignar la **misma** reserva no se interpreta como solape consigo misma. → `test_reasignar_la_misma_reserva_no_se_considera_solape`

### HU-12 · Identidad de una reserva (igualdad por datos, no por precio)
**Como** sistema
**quiero** que dos reservas se consideren la misma por cliente/habitación/fechas
**para** deduplicar correctamente, ignorando el precio.

**Criterios de aceptación**
- Dos reservas con mismos cliente, habitación y fechas son **iguales aunque difiera el precio**. → `test_igualdad_ignora_el_precio`
- Reservas con fechas distintas son distintas. → `test_reservas_distintas_por_fecha`
- Las listas de reservas (en cliente y habitación) son de solo lectura. → `test_reservas_son_solo_lectura`

---

## Épica 5 — Calidad transversal

### HU-13 · Errores de dominio comprensibles y compatibles
**Como** desarrollador que consume el modelo
**quiero** que las violaciones de reglas lancen excepciones de dominio
**para** distinguirlas, sin romper el manejo genérico de errores.

**Criterios de aceptación**
- Las validaciones lanzan `DominioError` y subclases (`PasaporteInvalido`, `ReservaInvalida`, `HotelInvalido`, `ClienteInvalido`, `EmpleadoInvalido`). → `test_pasaporte_invalido_lanza_error_de_dominio`, `test_reserva_invalida_lanza_error_de_dominio`, `test_cliente_sin_obra_social_lanza_error_de_dominio`, `test_empleado_sin_cargo_lanza_error_de_dominio`
- Todas heredan de `ValueError`: el código que captura `ValueError` sigue funcionando.

### HU-14 · Representación legible de los objetos
**Como** desarrollador
**quiero** imprimir objetos y listas y ver datos legibles
**para** depurar sin esfuerzo.

**Criterios de aceptación**
- Imprimir una lista de reservas muestra datos legibles, no la representación por defecto (`<... object at 0x...>`). → `test_repr_de_reserva_es_legible_en_listas`

### HU-15 · Grafo de objetos consistente extremo a extremo
**Como** sistema
**quiero** que al armar el escenario completo todas las relaciones queden coherentes
**para** confiar en la navegación entre entidades.

**Criterios de aceptación**
- Verificado por el test de integración `tests/test_integracion.py` (ciudad↔hotel, composición hotel→habitación, cliente→pasaporte y reservas, navegación desde la habitación, empleado↔legajo y empleado en hotel).

---

## Fuera de alcance (no implementado — en sincronía con el código)

Estas funcionalidades **no existen** en el modelo actual. Se listan para evitar
asumir capacidades inexistentes:

- **Cancelar / eliminar una reserva** (no hay método de baja; las reservas solo se agregan).
- **Quitar una habitación** de un hotel, o **dar de baja un empleado** de un hotel.
- **Modificar fechas/precio** de una reserva ya creada (es inmutable por convención: sin setters).
- **Pagos, facturación o estados de pago.**
- **Disponibilidad / búsqueda** de habitaciones libres por fecha (solo se valida el solapamiento al asignar).
- **Persistencia** (base de datos, archivos) y **interfaz de usuario / API**.
- **Validación del setter de pasaporte**: el formato se valida al construir `Pasaporte`, no al asignarlo al cliente.
