# Documentación Integrada del Proyecto — Reservas de Hotel

> **Documento maestro.** Integra en un solo lugar toda la documentación del proyecto. Se generó concatenando los archivos individuales, que **siguen siendo la fuente** (este archivo es una compilación; si algo cambia, se regenera desde ellos). El apéndice `CLAUDE.md` es configuración para agentes de IA, no documentación de cara a un lector humano; se incluye por completitud.

## Índice

1. Visión general
2. Documento del proyecto: misión, visión, objetivos y alcance
3. Reglas de negocio
4. Historias de usuario
5. Casos de uso (descripción textual)
6. Diagrama de casos de uso (UML)
7. Diagramas de clases (UML)
8. Diagramas de estado (UML)
9. Diagramas de secuencia (UML)
10. Apéndice — Guía para agentes (CLAUDE.md)


---

## 1. Visión general

<sub>Fuente: `README.md`</sub>

## Reservas de Hotel — versión Python

Modelo de dominio **educativo** de reservas de hotel, conversión a Python de un proyecto
de POO escrito originalmente en Java. Muestra de forma explícita los tipos de relación
entre objetos —herencia, asociación, agregación, composición, clase asociativa y
cardinalidad— usando mecanismos del lenguaje (properties, `ABC`, enums, `__eq__`/`__hash__`,
sincronización bidireccional), sin frameworks ni dependencias externas.

> El proyecto Java original se referencia como `../src`, pero no está incluido en este
> checkout. La intención del repositorio es **pedagógica**: por eso la validación, las
> relaciones y la inmutabilidad se escriben "a mano" en lugar de usar dataclasses/ORM.

### Requisitos

Python **3.8+**. Sólo **biblioteca estándar** (`enum`, `abc`, `re`, `datetime`, `decimal`).
Sin dependencias de runtime.

### Ejecutar

```bash
python main.py        # arma un grafo de objetos de ejemplo y lo imprime
```

### Pruebas y lint

```bash
python -m pytest                                   # suite completa (config en pyproject.toml)
python -m pytest tests/test_reserva.py             # un archivo
python -m pytest tests/test_reserva.py::test_igualdad_ignora_el_precio   # un solo test
python -m pytest -k solap                          # por palabra clave
python -m ruff check .                             # lint
```

La suite incluye un test (`tests/test_sincronia_docs.py`) que **verifica que cada test
citado en `usuario.md` y `casos.md` exista**, para que la documentación no se desincronice
del código. (`mypy` no está instalado en el entorno; los type hints son para IDE/legibilidad.)

### Estructura del proyecto

```
proyectoPython/
├── main.py                 # script de demostración (grafo de objetos)
├── pyproject.toml          # metadata + config de pytest y ruff
├── conftest.py             # hace importable `entidades` desde tests/
├── entidades/              # modelo de dominio (un módulo por clase)
│   ├── persona.py          # superclase abstracta (ABC) de Cliente y Empleado
│   ├── cliente.py          # Persona; pasaporte (0..1 unidir), reservas (1-N bidir)
│   ├── empleado.py         # Persona; cargo, legajo (1-1 bidir)
│   ├── pasaporte.py        # inmutable, valida formato XX-123456
│   ├── legajo.py           # 1-1 bidireccional con Empleado
│   ├── reserva.py          # clase asociativa N-N (Cliente ↔ Habitacion), sin doble booking
│   ├── ciudad.py           # contiene hoteles (agregación, 1-N bidir)
│   ├── hotel.py            # habitaciones (composición), empleados (1-N unidir)
│   ├── habitacion.py       # se crea vía Hotel.crear_habitacion (número único)
│   ├── cargos.py           # enum: Gerente, Administrativo, Conserje
│   ├── obra_social.py      # enum: OSDE, PAMI, SANCOR
│   ├── errores.py          # excepciones de dominio (DominioError y subclases)
│   └── _validacion.py      # helper de validación compartido (exigir_texto)
└── tests/                  # pytest: herencia, validaciones, relaciones, reserva, integración, sincronía
```

### Documentación

| Documento | Contenido |
|-----------|-----------|
| [`documento.md`](documento.md) | Misión, visión, objetivos, alcance y límites |
| [`reglas.md`](reglas.md) | Catálogo de reglas de negocio (regla → dónde → excepción → test) |
| [`usuario.md`](usuario.md) | Historias de usuario (con el test que verifica cada criterio) |
| [`casos.md`](casos.md) | Casos de uso (flujos paso a paso, descripción textual) |
| [`casos-uml.md`](casos-uml.md) | Diagrama de casos de uso (UML, Mermaid) |
| [`diagramas.md`](diagramas.md) | Diagramas de clases (UML, Mermaid) |
| [`estado.md`](estado.md) | Diagramas de estado (UML, Mermaid) |
| [`secuencia.md`](secuencia.md) | Diagramas de secuencia (UML, Mermaid) |
| [`proyectos.md`](proyectos.md) | Documento maestro: toda la documentación integrada |
| [`CLAUDE.md`](CLAUDE.md) | Guía para agentes de IA que trabajen en el repo |

### Modelo de dominio (relaciones)

- **Herencia:** `Persona` (abstracta) → `Cliente`, `Empleado`.
- **Agregación 1-N bidireccional:** `Ciudad` ↔ `Hotel` (un hotel puede mudarse de ciudad).
- **Composición 1-N bidireccional:** `Hotel` ↔ `Habitacion`.
- **1-1 bidireccional:** `Empleado` ↔ `Legajo`.
- **0..1 unidireccional:** `Cliente` → `Pasaporte`.
- **1-N unidireccional:** `Hotel` → `Empleado`.
- **Clase asociativa N-N:** `Reserva` entre `Cliente` y `Habitacion` (fechas, precio).

Detalle visual en [`diagramas.md`](diagramas.md).

### Reglas de dominio (validaciones)

El modelo rechaza estados inválidos lanzando una **excepción de dominio** (todas heredan de
`ValueError`, ver más abajo):

| Regla | Dónde | Excepción |
|-------|-------|-----------|
| Nombre/apellido no vacíos | `Persona` | `DominioError` |
| Obra social obligatoria | `Cliente` | `ClienteInvalido` |
| Cargo obligatorio (constructor y setter) | `Empleado` | `EmpleadoInvalido` |
| Número de legajo no vacío | `Legajo` | `DominioError` |
| Formato de pasaporte `XX-123456` | `Pasaporte` | `PasaporteInvalido` |
| `check_out` posterior a `check_in` (mínimo 1 noche) | `Reserva` | `ReservaInvalida` |
| Precio positivo (`> 0`) | `Reserva` | `ReservaInvalida` |
| Sin reservas solapadas en una habitación | `Reserva.asignar` | `ReservaInvalida` |
| Número de habitación único por hotel | `Hotel.crear_habitacion` | `HotelInvalido` |

### Excepciones de dominio (`errores.py`)

```
ValueError
└── DominioError
    ├── PasaporteInvalido
    ├── ReservaInvalida
    ├── HotelInvalido
    ├── ClienteInvalido
    └── EmpleadoInvalido
```

Como heredan de `ValueError`, el código que captura `ValueError` sigue funcionando; la
jerarquía propia permite distinguir por tipo de regla cuando hace falta.

### Equivalencias Java → Python

| Java | Python |
|------|--------|
| `abstract class` | `ABC` + guarda en `__init__` |
| `enum` | `enum.Enum` (con `__str__` → nombre) |
| `LocalDate` / `BigDecimal` | `datetime.date` / `decimal.Decimal` |
| `equals` / `hashCode` | `__eq__` / `__hash__` |
| `toString` | `__str__` / `__repr__` |
| `Collections.unmodifiableList` | getter que devuelve una copia (`list(...)`) |
| getters/setters | `@property` y setters |

### Decisiones de la conversión

- **Sincronización bidireccional** con guarda de identidad para evitar recursión infinita,
  desvinculando al socio anterior **desde ambos lados** (`Empleado`↔`Legajo`, `Hotel`↔`Ciudad`).
- **`Reserva` en dos fases**: se construye y luego se llama `asignar()` para enlazarla al
  cliente y a la habitación; `asignar()` rechaza el doble booking. Su `__eq__`/`__hash__`
  excluye el precio.
- **Excepciones de dominio unificadas**: toda violación de regla lanza una subclase de
  `DominioError`.
- **Corrección de un bug del original Java**: en `Ciudad.agregarHotel` el hotel se agregaba
  dos veces a la lista de la ciudad. En Python la mutación ocurre en un único lugar
  (el setter `Hotel.ciudad`), por lo que cada hotel aparece una sola vez.

### Calidad y estilo

- **Type hints** en todas las entidades vía `from __future__ import annotations` + bloques
  `TYPE_CHECKING`: las anotaciones quedan como strings (PEP 563), evitan imports circulares
  y conservan compatibilidad con Python 3.8+.
- **`__repr__`** en cada entidad (`__repr__ = __str__`) para que imprimir listas de objetos
  sea legible.
- **Encapsulamiento**: `Ciudad` no expone su lista interna; la pertenencia hotel-ciudad se
  coordina en un único punto (`Hotel.ciudad` → `Ciudad._vincular_hotel`/`_desvincular_hotel`).
- **Copias defensivas**: los getters de colecciones devuelven `list(...)` (sólo lectura).
- **Desarrollo con TDD** y documentación verificada contra el código.


---

## 2. Documento del proyecto: misión, visión, objetivos y alcance

<sub>Fuente: `documento.md`</sub>

## Documento del Proyecto — Reservas de Hotel (versión Python)

> **Nota de honestidad (importante).** Este documento **no agrega información nueva ni
> inventa objetivos**: sintetiza el propósito y el alcance que ya están presentes en
> `README.md`, `descripcion.txt`, `Explicacion Relaciones`, `CLAUDE.md`, el código de
> `entidades/` y los documentos `usuario.md` / `casos.md`. La misión y la visión
> **articulan el propósito educativo declarado** en esas fuentes; no describen metas
> comerciales, plazos, métricas ni roles que el proyecto no tiene.

---

### Misión

Modelar el dominio de **reservas de hotel** aplicando los conceptos fundamentales de
la **Programación Orientada a Objetos** (herencia, asociación, agregación, composición,
clase asociativa y cardinalidad), como **conversión a Python de un proyecto educativo
escrito originalmente en Java**, usando únicamente la biblioteca estándar.

*(Base: `README.md` — "Conversión a Python del proyecto educativo de POO en Java… Modela
el dominio de reservas de hotel mostrando herencia, asociación, agregación, composición y
cardinalidad"; `descripcion.txt` — "El sistema modela el dominio de reservas de hotel
utilizando los conceptos fundamentales de POO y diferentes tipos de relaciones entre clases".)*

### Visión

Ser un ejemplo de referencia **claro y correcto** de modelado de un dominio con POO en
Python: un código que enseña los tipos de relación entre objetos de forma explícita
(properties, `ABC`, enums, `__eq__`/`__hash__`, sincronización bidireccional), con sus
reglas de negocio verificadas por pruebas y su documentación en sincronía con el código.

*(Base: el carácter pedagógico declarado en `CLAUDE.md` — "modelo de dominio educativo…
la intención es pedagógica"; la tabla de equivalencias Java→Python del `README.md`; y el
flujo de trabajo con TDD y documentación trazable establecido en el repositorio.)*

### Objetivo general

Representar, mediante clases Python, un sistema de gestión de hoteles que muestre cómo
interactúan personas, clientes, empleados, reservas, habitaciones, hoteles y ciudades,
y las relaciones de cardinalidad entre ellos.

*(Base: `Explicacion Relaciones` — "El código representa un sistema de gestión de hoteles
con clases para modelar personas, clientes, empleados, reservas, habitaciones, hoteles y
ciudades. Las relaciones entre estas clases definen cómo interactúan…".)*

### Objetivos específicos

Cada objetivo corresponde a algo que el código **efectivamente implementa** (verificable):

1. **Herencia ("es-una").** `Persona` como superclase abstracta de `Cliente` y `Empleado`.
2. **Agregación 1-N bidireccional.** `Ciudad` ↔ `Hotel`, con posibilidad de mover un hotel de ciudad.
3. **Composición 1-N bidireccional.** `Hotel` ↔ `Habitacion` (las habitaciones se crean dentro del hotel).
4. **Relación 1-1 bidireccional.** `Empleado` ↔ `Legajo`, manteniendo la consistencia desde ambos lados.
5. **Relación 1-1 unidireccional opcional (0..1).** `Cliente` → `Pasaporte`.
6. **Relación 1-N unidireccional.** `Hotel` → `Empleado`.
7. **Clase asociativa N-N con atributos propios.** `Reserva` entre `Cliente` y `Habitacion`, con fechas y precio.
8. **Reproducir equivalencias idiomáticas Java→Python.** `abstract class`→`ABC`, `enum`→`enum.Enum`, `equals/hashCode`→`__eq__/__hash__`, `toString`→`__str__`, getters/setters→`@property`, listas inmutables→copias defensivas.
9. **Hacer cumplir reglas de dominio**, lanzando excepciones de dominio (`DominioError` y subclases): nombres/textos no vacíos, obra social y cargo obligatorios, formato de pasaporte `XX-123456`, `check_out` posterior a `check_in`, precio positivo, número de habitación único por hotel y ausencia de reservas solapadas.

*(Base: `descripcion.txt`, `Explicacion Relaciones`, tabla de equivalencias del `README.md`,
código de `entidades/`, y las reglas listadas en `usuario.md` / `casos.md`.)*

### Alcance (qué incluye el proyecto)

- Las **entidades del dominio** y sus relaciones, en el paquete `entidades/`.
- Las **validaciones y reglas de negocio** enumeradas en los objetivos específicos.
- Un **script de demostración** (`main.py`) que arma un grafo de objetos de ejemplo y lo imprime.
- Una **suite de pruebas** en `pytest` (69 casos al momento de escribir) que cubre herencia,
  validaciones, relaciones, `Reserva` e integración end-to-end, además de un test que valida
  la sincronía entre la documentación y el código.
- **Documentación del proyecto:** `README.md`, `descripcion.txt`, `Explicacion Relaciones`,
  `CLAUDE.md`, `usuario.md`, `casos.md` y este documento.

### Límites (qué NO incluye — fuera de alcance)

Las siguientes funcionalidades **no existen** en el modelo actual (en sincronía con el código,
según lo ya documentado en `usuario.md` y `casos.md`):

- **Sin interfaz de usuario ni API** (es un modelo de dominio, no una aplicación ejecutable de cara al usuario).
- **Sin persistencia** (base de datos o archivos).
- **Sin pagos ni facturación.**
- **Sin cancelar o eliminar reservas**, ni modificar fechas/precio de una reserva ya creada (inmutable por convención).
- **Sin dar de baja habitaciones ni empleados** de un hotel.
- **Sin consulta de disponibilidad** de habitaciones por fecha (solo se valida el solapamiento al asignar una reserva).
- El **setter de pasaporte no valida**: el formato se controla únicamente al construir `Pasaporte`.

### Restricciones técnicas

- **Lenguaje:** Python, objetivo **3.8+**.
- **Dependencias:** únicamente la **biblioteca estándar** (`enum`, `abc`, `re`, `datetime`,
  `decimal`); sin dependencias externas de runtime.
- **Herramientas de desarrollo presentes en el entorno:** `pytest` y `ruff`. (`mypy` no está
  instalado; los type hints sirven para IDE y legibilidad.)

---

#### Base documental (fuentes, para trazabilidad)

| Fuente | Aporta |
|--------|--------|
| `README.md` | Propósito (conversión educativa Java→Python), requisitos, equivalencias, decisiones de conversión |
| `descripcion.txt` | Conceptos de POO y descripción de cada relación |
| `Explicacion Relaciones` | Herencia, asociación y cardinalidades en detalle |
| `CLAUDE.md` | Carácter pedagógico y convenciones del proyecto |
| `entidades/` (código) | Implementación real de entidades, relaciones y validaciones |
| `usuario.md` / `casos.md` | Reglas de dominio y alcance/no-alcance ya verificados contra el código |


---

## 3. Reglas de negocio

<sub>Fuente: `reglas.md`</sub>

## Reglas de Negocio — Reservas de Hotel

> Catálogo de reglas **en sincronía con el código** de `entidades/`. Cada regla indica
> dónde se aplica, qué excepción lanza (si corresponde) y el test que la verifica. Todas
> las excepciones de dominio heredan de `ValueError` (ver `errores.py`). Al final se listan
> las **no-reglas**: cosas que el modelo deliberadamente NO restringe.

### 1. Datos obligatorios y formatos

| ID | Regla | Dónde | Excepción | Test |
|----|-------|-------|-----------|------|
| RN-01 | El nombre y el apellido de una persona no pueden ser nulos ni estar vacíos | `Persona.__init__` (vía `exigir_texto`) | `DominioError` | `test_persona_nombre_invalido` |
| RN-02 | Un cliente debe tener obra social (`ObraSocial`) | `Cliente.__init__` | `ClienteInvalido` | `test_cliente_requiere_obra_social`, `test_cliente_sin_obra_social_lanza_error_de_dominio` |
| RN-03 | Un empleado debe tener cargo (`Cargos`), también al actualizarlo | `Empleado.__init__` y setter `cargo` | `EmpleadoInvalido` | `test_empleado_requiere_cargo`, `test_empleado_set_cargo_none_falla`, `test_empleado_sin_cargo_lanza_error_de_dominio`, `test_empleado_set_cargo_none_lanza_error_de_dominio` |
| RN-04 | El número de legajo no puede ser nulo ni estar vacío | `Legajo.__init__` (vía `exigir_texto`) | `DominioError` | `test_legajo_numero_invalido` |
| RN-05 | El número de pasaporte debe cumplir el formato `XX-123456` (2 mayúsculas, guion, 6 dígitos) | `Pasaporte.__init__` | `PasaporteInvalido` | `test_pasaporte_valido`, `test_pasaporte_invalido`, `test_pasaporte_invalido_lanza_error_de_dominio` |
| RN-06 | El nombre de un hotel no puede ser nulo ni estar vacío | `Hotel.__init__` (vía `exigir_texto`) | `DominioError` | `test_hotel_nombre_invalido` |
| RN-07 | El nombre de una ciudad no puede ser nulo ni estar vacío | `Ciudad.__init__` (vía `exigir_texto`) | `DominioError` | `test_ciudad_nombre_invalido` |

### 2. Reglas de las reservas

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

### 3. Relaciones e integridad

| ID | Regla | Dónde | Excepción | Test |
|----|-------|-------|-----------|------|
| RN-16 | Un hotel no puede tener dos habitaciones con el mismo número | `Hotel.crear_habitacion` | `HotelInvalido` | `test_crear_habitacion_numero_duplicado_falla`, `test_crear_habitacion_distinto_numero_ok` |
| RN-17 | Una habitación se crea **dentro** de un hotel y queda enlazada en ambos sentidos (composición) | `Hotel.crear_habitacion` | — | `test_crear_habitacion_la_enlaza_al_hotel` |
| RN-18 | Agregar un hotel a una ciudad enlaza ambos extremos; agregar el mismo no lo duplica | `Ciudad.agregar_hotel` | — | `test_agregar_hotel_enlaza_ambos_extremos`, `test_agregar_hotel_no_duplica` |
| RN-19 | Mover un hotel a otra ciudad lo quita de la anterior (agregación; un único punto de mutación) | setter `Hotel.ciudad` | — | `test_mover_hotel_de_ciudad_limpia_la_anterior` |
| RN-20 | Agregar el mismo empleado a un hotel no lo duplica (1-N unidireccional) | `Hotel.agregar_empleado` | — | `test_agregar_empleado_no_duplica` |
| RN-21 | Empleado y legajo se sincronizan desde **ambos** lados; reasignar desvincula al anterior sin dejar referencias colgadas | setters `Empleado.legajo` / `Legajo.empleado` | — | `test_empleado_legajo_sincroniza_ambos_lados`, `test_setear_desde_el_legajo_tambien_sincroniza`, `test_reasignar_legajo_desvincula_el_anterior`, `test_reasignar_empleado_desde_el_legajo_desvincula_el_anterior`, `test_desvincular_empleado_desde_el_legajo` |
| RN-22 | Un cliente puede tener pasaporte o no (cardinalidad 0..1, unidireccional) | `Cliente` (`pasaporte` por defecto `None`) | — | `test_cliente_sin_pasaporte_por_defecto`, `test_cliente_con_pasaporte` |

### 4. Inmutabilidad y encapsulamiento

| ID | Regla | Dónde | Test |
|----|-------|-------|------|
| RN-23 | Los getters de colecciones devuelven **copias de solo lectura** (no se puede mutar el estado interno desde afuera) | `Ciudad.hoteles`, `Hotel.habitaciones`, `Cliente.reservas`, `Habitacion.reservas` | `test_hoteles_es_solo_lectura`, `test_habitaciones_es_solo_lectura`, `test_reservas_son_solo_lectura` |
| RN-24 | `Pasaporte` es inmutable (solo expone su número) y `Reserva` es inmutable por convención (sin setters) | `Pasaporte`, `Reserva` | — (cubierto indirectamente) |

### No-reglas (lo que el modelo NO restringe — en sincronía con el código)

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


---

## 4. Historias de usuario

<sub>Fuente: `usuario.md`</sub>

## Historias de Usuario — Reservas de Hotel

> Estas historias están **en sincronía con el código**: cada criterio de aceptación
> describe una regla que el modelo de dominio (`entidades/`) realmente hace cumplir,
> y se referencia el test que la verifica. Lo que el código **no** implementa está
> listado al final, en *Fuera de alcance*, para no prometer lo que no existe.
>
> Nota de contexto: el proyecto es un **modelo de dominio educativo** (POO), sin UI
> ni persistencia. Los "roles" son conceptuales; la "acción" se ejerce construyendo
> y vinculando objetos del dominio.

---

### Épica 1 — Personas (clientes y empleados)

#### HU-01 · Un cliente es una persona con datos válidos
**Como** sistema de reservas
**quiero** registrar clientes con nombre, apellido y obra social
**para** poder asociarles reservas y un pasaporte.

**Criterios de aceptación**
- `Cliente` hereda de `Persona` (relación "es-una"). → `test_cliente_es_una_persona`
- Nombre y apellido no pueden ser nulos ni estar vacíos/en blanco. → `test_persona_nombre_invalido`
- La obra social es **obligatoria** (enum `ObraSocial`: OSDE, PAMI, SANCOR). → `test_cliente_requiere_obra_social`
- `Persona` es abstracta: no se puede instanciar directamente. → `test_persona_es_abstracta_no_instanciable`

#### HU-02 · Un empleado es una persona con un cargo
**Como** hotel
**quiero** registrar empleados con un cargo
**para** asignarles un legajo y vincularlos al hotel.

**Criterios de aceptación**
- `Empleado` hereda de `Persona`. → `test_empleado_es_una_persona`
- El cargo es **obligatorio** (enum `Cargos`: Gerente, Administrativo, Conserje). → `test_empleado_requiere_cargo`
- El cargo puede actualizarse, pero nunca a `None`. → `test_empleado_set_cargo_none_falla`

---

### Épica 2 — Documentación de personas

#### HU-03 · Asignar un pasaporte a un cliente (opcional)
**Como** cliente
**quiero** poder tener un pasaporte con formato válido
**para** identificarme, aunque no sea obligatorio.

**Criterios de aceptación**
- Un cliente recién creado **no tiene** pasaporte (cardinalidad 0..1). → `test_cliente_sin_pasaporte_por_defecto`
- Se le puede asignar un pasaporte. → `test_cliente_con_pasaporte`
- El pasaporte solo se construye si cumple el formato `XX-123456` (2 mayúsculas, guion, 6 dígitos). → `test_pasaporte_valido`, `test_pasaporte_invalido`
- La relación es **unidireccional**: el cliente conoce su pasaporte, el pasaporte no conoce al cliente.

#### HU-04 · Cada empleado tiene un legajo único (bidireccional)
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

### Épica 3 — Geografía y alojamiento

#### HU-05 · Registrar ciudades y sus hoteles (agregación)
**Como** sistema
**quiero** que una ciudad agrupe varios hoteles
**para** ubicarlos geográficamente, sin que dependan de la ciudad para existir.

**Criterios de aceptación**
- El nombre de la ciudad no puede ser nulo ni vacío. → `test_ciudad_nombre_invalido`
- Agregar un hotel a una ciudad enlaza ambos extremos. → `test_agregar_hotel_enlaza_ambos_extremos`
- Agregar el mismo hotel dos veces no lo duplica. → `test_agregar_hotel_no_duplica`
- La lista de hoteles es de **solo lectura** desde afuera. → `test_hoteles_es_solo_lectura`

#### HU-06 · Mover un hotel de una ciudad a otra
**Como** administrador
**quiero** reubicar un hotel en otra ciudad
**para** reflejar cambios sin recrearlo (agregación débil).

**Criterios de aceptación**
- Al agregar el hotel a una nueva ciudad, se quita de la anterior. → `test_mover_hotel_de_ciudad_limpia_la_anterior`
- El hotel apunta siempre a su ciudad actual.

#### HU-07 · Crear habitaciones dentro de un hotel (composición)
**Como** hotel
**quiero** crear habitaciones que solo existen dentro de mí
**para** modelar la composición fuerte hotel–habitación.

**Criterios de aceptación**
- Las habitaciones se crean vía `Hotel.crear_habitacion(numero, tipo)` y quedan enlazadas al hotel. → `test_crear_habitacion_la_enlaza_al_hotel`
- El **número de habitación es único dentro del hotel**: crear una repetida falla. → `test_crear_habitacion_numero_duplicado_falla`, `test_crear_habitacion_distinto_numero_ok`
- La lista de habitaciones es de solo lectura desde afuera. → `test_habitaciones_es_solo_lectura`

#### HU-08 · Asignar empleados a un hotel (unidireccional)
**Como** hotel
**quiero** tener una lista de empleados
**para** saber quiénes trabajan ahí, sin que el empleado dependa del hotel.

**Criterios de aceptación**
- Un hotel puede tener muchos empleados; agregar el mismo no lo duplica. → `test_agregar_empleado_no_duplica`
- La relación es **unidireccional**: el empleado no conoce a su hotel.

---

### Épica 4 — Reservas (núcleo del dominio)

#### HU-09 · Crear una reserva válida
**Como** cliente
**quiero** reservar una habitación para un rango de fechas a un precio
**para** asegurar mi estadía.

**Criterios de aceptación**
- La reserva exige cliente, habitación, check-in, check-out y precio no nulos. → `test_reserva_requiere_campos_no_nulos`
- El **check-out debe ser posterior al check-in** (mínimo 1 noche; no se permite 0 noches). → `test_reserva_checkout_antes_de_checkin_falla`, `test_reserva_checkout_igual_a_checkin_falla`
- El **precio debe ser positivo** (`> 0`). → `test_reserva_precio_no_positivo_falla`

#### HU-10 · Activar la reserva (alta en dos fases)
**Como** sistema
**quiero** construir la reserva y luego activarla explícitamente
**para** controlar cuándo queda enlazada al cliente y a la habitación.

**Criterios de aceptación**
- Una reserva recién construida **existe pero no está enlazada** (no figura en cliente ni habitación). → `test_reserva_recien_creada_no_esta_enlazada`
- Llamar a `asignar()` la registra en **ambos extremos** (cliente y habitación). → `test_asignar_enlaza_ambos_extremos`
- Llamar `asignar()` dos veces no duplica la reserva. → `test_asignar_no_duplica`

#### HU-11 · Evitar el doble booking
**Como** hotel
**quiero** rechazar dos reservas que se pisan en la misma habitación
**para** no vender la misma habitación dos veces.

**Criterios de aceptación**
- Activar una reserva cuyas fechas **solapan** con otra ya activa en esa habitación falla, y la reserva conflictiva no queda registrada. → `test_reservas_solapadas_en_misma_habitacion_fallan`
- Reservas **consecutivas** (check-out de una = check-in de la otra) **no** solapan: el día de salida la habitación se libera. → `test_reservas_consecutivas_no_solapan`
- Reasignar la **misma** reserva no se interpreta como solape consigo misma. → `test_reasignar_la_misma_reserva_no_se_considera_solape`

#### HU-12 · Identidad de una reserva (igualdad por datos, no por precio)
**Como** sistema
**quiero** que dos reservas se consideren la misma por cliente/habitación/fechas
**para** deduplicar correctamente, ignorando el precio.

**Criterios de aceptación**
- Dos reservas con mismos cliente, habitación y fechas son **iguales aunque difiera el precio**. → `test_igualdad_ignora_el_precio`
- Reservas con fechas distintas son distintas. → `test_reservas_distintas_por_fecha`
- Las listas de reservas (en cliente y habitación) son de solo lectura. → `test_reservas_son_solo_lectura`

---

### Épica 5 — Calidad transversal

#### HU-13 · Errores de dominio comprensibles y compatibles
**Como** desarrollador que consume el modelo
**quiero** que las violaciones de reglas lancen excepciones de dominio
**para** distinguirlas, sin romper el manejo genérico de errores.

**Criterios de aceptación**
- Las validaciones lanzan `DominioError` y subclases (`PasaporteInvalido`, `ReservaInvalida`, `HotelInvalido`, `ClienteInvalido`, `EmpleadoInvalido`). → `test_pasaporte_invalido_lanza_error_de_dominio`, `test_reserva_invalida_lanza_error_de_dominio`, `test_cliente_sin_obra_social_lanza_error_de_dominio`, `test_empleado_sin_cargo_lanza_error_de_dominio`
- Todas heredan de `ValueError`: el código que captura `ValueError` sigue funcionando.

#### HU-14 · Representación legible de los objetos
**Como** desarrollador
**quiero** imprimir objetos y listas y ver datos legibles
**para** depurar sin esfuerzo.

**Criterios de aceptación**
- Imprimir una lista de reservas muestra datos legibles, no la representación por defecto (`<... object at 0x...>`). → `test_repr_de_reserva_es_legible_en_listas`

#### HU-15 · Grafo de objetos consistente extremo a extremo
**Como** sistema
**quiero** que al armar el escenario completo todas las relaciones queden coherentes
**para** confiar en la navegación entre entidades.

**Criterios de aceptación**
- Verificado por el test de integración `tests/test_integracion.py` (ciudad↔hotel, composición hotel→habitación, cliente→pasaporte y reservas, navegación desde la habitación, empleado↔legajo y empleado en hotel).

---

### Fuera de alcance (no implementado — en sincronía con el código)

Estas funcionalidades **no existen** en el modelo actual. Se listan para evitar
asumir capacidades inexistentes:

- **Cancelar / eliminar una reserva** (no hay método de baja; las reservas solo se agregan).
- **Quitar una habitación** de un hotel, o **dar de baja un empleado** de un hotel.
- **Modificar fechas/precio** de una reserva ya creada (es inmutable por convención: sin setters).
- **Pagos, facturación o estados de pago.**
- **Disponibilidad / búsqueda** de habitaciones libres por fecha (solo se valida el solapamiento al asignar).
- **Persistencia** (base de datos, archivos) y **interfaz de usuario / API**.
- **Validación del setter de pasaporte**: el formato se valida al construir `Pasaporte`, no al asignarlo al cliente.


---

## 5. Casos de uso (descripción textual)

<sub>Fuente: `casos.md`</sub>

## Casos de Uso — Reservas de Hotel

> **En sincronía con el código.** Cada flujo principal corresponde a métodos reales
> del paquete `entidades/`, y cada flujo de excepción a una validación que el modelo
> efectivamente aplica (con su excepción de dominio y el test que la verifica).
>
> El proyecto es un **modelo de dominio educativo** sin UI ni persistencia, así que
> los "actores" son conceptuales y la interacción se ejerce construyendo y vinculando
> objetos. Las excepciones de dominio (`DominioError` y subclases) heredan de
> `ValueError`.

### Actores

- **Administrador**: gestiona la estructura — ciudades, hoteles, habitaciones y empleados.
- **Recepcionista**: gestiona clientes, su documentación y las reservas.

(En el código no hay distinción de permisos; los roles son una guía de lectura.)

### Diagrama de casos de uso (texto)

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

### CU-01 · Registrar una ciudad
- **Actor principal:** Administrador
- **Precondiciones:** ninguna.
- **Flujo principal:**
  1. El actor crea una `Ciudad` con un nombre.
  2. El sistema valida el nombre y la deja lista para alojar hoteles.
- **Flujos de excepción:**
  - 1a. Nombre nulo o vacío → `DominioError` (vía `exigir_texto`). *(test_ciudad_nombre_invalido)*
- **Postcondiciones:** existe una ciudad sin hoteles (`ciudad.hoteles == []`).

### CU-02 · Registrar un hotel en una ciudad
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

### CU-03 · Mover un hotel de una ciudad a otra
- **Actor principal:** Administrador
- **Precondiciones:** el hotel pertenece a una ciudad de origen.
- **Flujo principal:**
  1. El actor invoca `ciudad_destino.agregar_hotel(hotel)`.
  2. El sistema desvincula el hotel de la ciudad de origen y lo vincula a la de destino (la mutación ocurre en un único punto: el setter `Hotel.ciudad`, que delega en `Ciudad._vincular_hotel`/`_desvincular_hotel`).
- **Postcondiciones:** el hotel ya no figura en la ciudad de origen y sí en la de destino; `hotel.ciudad` apunta al destino. *(test_mover_hotel_de_ciudad_limpia_la_anterior)*

### CU-04 · Crear una habitación en un hotel
- **Actor principal:** Administrador
- **Precondiciones:** el hotel existe (CU-02).
- **Flujo principal:**
  1. El actor invoca `hotel.crear_habitacion(numero, tipo)`.
  2. El sistema crea la habitación **dentro** del hotel (composición) y la enlaza en ambos sentidos (`hab.hotel` y `hotel.habitaciones`). *(test_crear_habitacion_la_enlaza_al_hotel)*
- **Flujos de excepción:**
  - 1a. Ya existe una habitación con ese número en el hotel → `HotelInvalido`. *(test_crear_habitacion_numero_duplicado_falla)*
- **Postcondiciones:** la habitación existe asociada al hotel; la lista de habitaciones es de solo lectura. *(test_habitaciones_es_solo_lectura, test_crear_habitacion_distinto_numero_ok)*

### CU-05 · Registrar un empleado con su legajo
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

### CU-06 · Asignar un empleado a un hotel
- **Actor principal:** Administrador
- **Precondiciones:** existen el hotel (CU-02) y el empleado (CU-05).
- **Flujo principal:**
  1. El actor invoca `hotel.agregar_empleado(empleado)`.
  2. El sistema agrega el empleado a la lista del hotel (1-N unidireccional: el empleado no conoce a su hotel).
- **Flujos de excepción:**
  - 1a. El empleado ya estaba asignado → no se duplica. *(test_agregar_empleado_no_duplica)*
- **Postcondiciones:** el empleado figura en `hotel.empleados`.

### CU-07 · Registrar un cliente
- **Actor principal:** Recepcionista
- **Precondiciones:** ninguna.
- **Flujo principal:**
  1. El actor crea un `Cliente` con nombre, apellido y una `ObraSocial`.
  2. El sistema lo deja listo, sin pasaporte y sin reservas.
- **Flujos de excepción:**
  - 1a. Nombre/apellido inválidos → `DominioError`. *(test_persona_nombre_invalido)*
  - 1b. Obra social nula → `ClienteInvalido`. *(test_cliente_requiere_obra_social, test_cliente_sin_obra_social_lanza_error_de_dominio)*
- **Postcondiciones:** cliente sin pasaporte (`pasaporte is None`) ni reservas. *(test_cliente_sin_pasaporte_por_defecto)*

### CU-08 · Asignar un pasaporte a un cliente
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

### CU-09 · Crear y activar una reserva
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

### Reglas de negocio transversales (aplican a varios CU)

| Regla | Excepción | Verificado por |
|-------|-----------|----------------|
| Texto obligatorio no vacío (nombres, números de legajo) | `DominioError` | varios `*_nombre_invalido`, `test_legajo_numero_invalido` |
| Formato de pasaporte `XX-123456` | `PasaporteInvalido` | `test_pasaporte_invalido` |
| Reserva: fechas y precio coherentes, sin solapamiento | `ReservaInvalida` | tests de `test_reserva.py` / `test_validaciones.py` |
| Número de habitación único por hotel | `HotelInvalido` | `test_crear_habitacion_numero_duplicado_falla` |
| Obra social del cliente obligatoria | `ClienteInvalido` | `test_cliente_sin_obra_social_lanza_error_de_dominio` |
| Cargo del empleado obligatorio | `EmpleadoInvalido` | `test_empleado_sin_cargo_lanza_error_de_dominio` |
| Listas expuestas inmutables (copias defensivas) | — | `*_es_solo_lectura` |

### Casos NO soportados (fuera de alcance, en sincronía con el código)

No existen como operación en el modelo actual:
- Cancelar/eliminar una reserva; modificar sus fechas o precio (inmutable por convención).
- Quitar una habitación de un hotel; dar de baja un empleado de un hotel.
- Consultar disponibilidad de habitaciones por fecha (solo se valida el solapamiento al asignar).
- Pagos, facturación, persistencia o interfaz de usuario/API.


---

## 6. Diagrama de casos de uso (UML)

<sub>Fuente: `casos-uml.md`</sub>

## Diagrama de Casos de Uso (UML) — Reservas de Hotel

> **Aclaración técnica:** Mermaid **no** tiene un tipo nativo de diagrama de casos de uso
> UML. Se emula con un `flowchart`: los **actores** a los costados y los **casos de uso**
> como óvalos dentro del límite del sistema. Es el complemento visual del documento
> textual `casos.md` (donde están los flujos paso a paso). Actores y casos de uso son los
> mismos definidos allí.

```mermaid
flowchart LR
    Admin["Administrador"]
    Recep["Recepcionista"]

    subgraph Sistema["Sistema de Reservas"]
        direction TB
        CU01(["CU-01 · Registrar ciudad"])
        CU02(["CU-02 · Registrar hotel en ciudad"])
        CU03(["CU-03 · Mover hotel de ciudad"])
        CU04(["CU-04 · Crear habitación en hotel"])
        CU05(["CU-05 · Registrar empleado con legajo"])
        CU06(["CU-06 · Asignar empleado a hotel"])
        CU07(["CU-07 · Registrar cliente"])
        CU08(["CU-08 · Asignar pasaporte a cliente"])
        CU09(["CU-09 · Crear y activar una reserva"])
    end

    Admin --- CU01
    Admin --- CU02
    Admin --- CU03
    Admin --- CU04
    Admin --- CU05
    Admin --- CU06

    Recep --- CU07
    Recep --- CU08
    Recep --- CU09
```

### Dependencias entre casos de uso (precondiciones)

Algunos casos requieren que otro se haya ejecutado antes (precondiciones declaradas en
`casos.md`). Se modelan como relaciones `«include»` aproximadas:

```mermaid
flowchart TB
    CU01(["CU-01 Registrar ciudad"])
    CU02(["CU-02 Registrar hotel en ciudad"])
    CU04(["CU-04 Crear habitación"])
    CU05(["CU-05 Registrar empleado con legajo"])
    CU06(["CU-06 Asignar empleado a hotel"])
    CU07(["CU-07 Registrar cliente"])
    CU09(["CU-09 Crear y activar reserva"])

    CU02 -. requiere .-> CU01
    CU04 -. requiere .-> CU02
    CU06 -. requiere .-> CU02
    CU06 -. requiere .-> CU05
    CU09 -. requiere .-> CU04
    CU09 -. requiere .-> CU07
```

> Las dependencias salen de las **precondiciones** de cada caso de uso en `casos.md`
> (p. ej. CU-09 "Crear y activar una reserva" requiere que existan el cliente —CU-07— y
> la habitación —CU-04—).


---

## 7. Diagramas de clases (UML)

<sub>Fuente: `diagramas.md`</sub>

## Diagramas UML — Reservas de Hotel

> Diagramas de clases en **Mermaid**, fieles al código de `entidades/`.
> Convención de visibilidad: `-` estado interno (atributos `_xxx`), `+` API pública
> (properties y métodos). Todas las entidades definen además `__str__` y `__repr__`
> (omitidos en los diagramas salvo donde tienen significado de dominio, como
> `Reserva.__eq__`/`__hash__`).

### 1. Diagrama de clases del dominio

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

### 2. Enumeraciones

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

### 3. Jerarquía de excepciones de dominio (`errores.py`)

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

#### Resumen de relaciones (referencia rápida)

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


---

## 8. Diagramas de estado (UML)

<sub>Fuente: `estado.md`</sub>

## Diagramas de Estado UML — Reservas de Hotel

> Diagramas de estado en **Mermaid**, fieles al comportamiento del código de
> `entidades/`. Solo se modelan las entidades/vínculos que **realmente cambian de
> estado** ante eventos; las clases puramente estructurales (p. ej. `Pasaporte`,
> inmutable) no tienen ciclo de vida y no se incluyen.

### 1. Ciclo de vida de una `Reserva` (alta en dos fases)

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

### 2. Vínculo `Empleado` ↔ `Legajo` (1-1 bidireccional)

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

### 3. Vínculo `Hotel` respecto de `Ciudad` (agregación)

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

#### Notas de alcance (en sincronía con el código)

- **`Reserva`** es el único objeto con ciclo de vida de dos fases; una vez **Activa**,
  no hay transición de salida (no existe cancelar/eliminar en el modelo).
- Los **vínculos** `Empleado–Legajo` y `Hotel–Ciudad` tienen estados de
  "vinculado / no vinculado" porque sus setters permiten asignar, reasignar y
  (en el legajo) desvincular.
- `Cliente`–`Pasaporte` también admite "con/sin pasaporte", pero es trivial
  (asignación unidireccional sin sincronización ni desvinculación gestionada);
  por eso no se diagrama aparte.


---

## 9. Diagramas de secuencia (UML)

<sub>Fuente: `secuencia.md`</sub>

## Diagramas de Secuencia UML — Reservas de Hotel

> Diagramas de secuencia en **Mermaid**, fieles a las llamadas reales entre objetos de
> `entidades/`. Cada interacción corresponde a métodos que existen en el código.

### 1. Crear y activar una reserva (CU-09)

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

### 2. Asignar un legajo a un empleado (CU-05 · 1-1 bidireccional)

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

### 3. Agregar / mover un hotel a una ciudad (CU-02 / CU-03 · agregación)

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

### 4. Crear una habitación en un hotel (CU-04 · composición)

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


---

## 10. Apéndice — Guía para agentes (CLAUDE.md)

<sub>Fuente: `CLAUDE.md`</sub>

## CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

### Qué es este proyecto

Modelo de dominio de **reservas de hotel** escrito en POO con Python, **conversión educativa de un proyecto Java** (el README lo referencia como `../src`, que no está presente en este checkout). El objetivo es *enseñar* relaciones entre objetos (herencia, asociación, agregación, composición, clase asociativa, cardinalidad) usando mecanismos crudos del lenguaje: `@property`/setters, `ABC`, `__eq__`/`__hash__`, `__str__`, enums.

Esto define la regla más importante del repo: **la intención es pedagógica.** No migres las entidades a `@dataclass`, Pydantic, attrs ni ORMs — eso taparía justamente lo que el proyecto existe para mostrar (validación a mano, properties, sincronización bidireccional explícita). Solo stdlib, sin dependencias externas. Target Python 3.8+.

### Comandos

```bash
python main.py                                   # arma el grafo de ejemplo y lo imprime
python -m pytest                                 # suite completa (config en pyproject.toml)
python -m pytest tests/test_reserva.py           # un archivo
python -m pytest tests/test_reserva.py::test_igualdad_ignora_el_precio  # un solo test
python -m pytest -k solap                         # tests por palabra clave
python -m ruff check .                            # lint (config en pyproject.toml)
```

`ruff` está instalado y la suite pasa limpia (`All checks passed!`). `mypy` **no** está instalado en este entorno, así que los type hints sirven para IDE/legibilidad, no para chequeo en CI. No hay paso de build (es código fuente puro, sin empaquetar).

### Arquitectura

Todo el dominio vive en el paquete `entidades/` (un módulo por clase). `main.py` es solo un script de demostración que construye un grafo de objetos. Las relaciones entre entidades **son** la arquitectura — entenderlas requiere leer varios archivos juntos:

- **Herencia:** `Persona` (ABC, no instanciable) → `Cliente`, `Empleado`.
- **Agregación 1-N bidireccional:** `Ciudad` ↔ `Hotel`. Un hotel puede mudarse de ciudad.
- **Composición 1-N bidireccional:** `Hotel` ↔ `Habitacion` (se crean vía `Hotel.crear_habitacion`, nunca instanciando `Habitacion` directo).
- **1-1 bidireccional:** `Empleado` ↔ `Legajo`.
- **1-1 unidireccional opcional (0..1):** `Cliente` → `Pasaporte`.
- **1-N unidireccional:** `Hotel` → `Empleado` (el empleado no conoce su hotel).
- **Clase asociativa N-N:** `Reserva` vincula `Cliente` ↔ `Habitacion` con datos propios (fechas, precio).

`errores.py` define la jerarquía de excepciones de dominio y `_validacion.py` el helper de validación compartido.

### Convenciones críticas (no obvias — respetarlas al editar)

- **Sincronización bidireccional con guarda de identidad.** Los setters de relaciones bidireccionales (`Empleado.legajo`, `Legajo.empleado`, `Hotel.ciudad`) deben: setear el campo propio PRIMERO, luego desvincular al socio anterior, luego enlazar el nuevo. La guarda `is not` es lo que corta la recursión mutua entre los dos setters. **Ambos lados deben desvincular al anterior** — si solo un lado lo hace, reasignar desde el otro lado deja un socio colgado (fue un bug real).

- **`Reserva` es de dos fases:** se construye y LUEGO se llama `.asignar()`, que la registra en cliente y habitación. Una `Reserva` recién construida existe pero no está enlazada. `asignar()` además **rechaza solapamiento de fechas** en la misma habitación (check-out exclusivo: reservas consecutivas no se pisan).

- **`Reserva.__eq__`/`__hash__` excluyen el precio** a propósito (igual que el Java original). Dos reservas con mismo cliente/habitación/fechas y distinto precio son iguales.

- **`Ciudad` no expone su lista interna.** La pertenencia hotel-ciudad se muta en un ÚNICO lugar: el setter `Hotel.ciudad`, que delega en `Ciudad._vincular_hotel`/`_desvincular_hotel`. No manipular `Ciudad._hoteles` desde afuera.

- **Getters de colecciones devuelven copias** (`list(self._xxx)`) — equivalente a `Collections.unmodifiableList`. No romper esto.

- **Type hints:** `from __future__ import annotations` + bloque `TYPE_CHECKING` para referencias cruzadas entre entidades (evita imports circulares). Enums y helpers se importan directo.

- **`__repr__ = __str__`** en cada entidad, para que imprimir listas de objetos sea legible.

- **Validación:** texto no vacío vía `exigir_texto()` de `_validacion.py`; los errores de dominio (`DominioError` y subclases en `errores.py`) **heredan de `ValueError`**, así que capturar `ValueError` sigue funcionando.

### Reglas de dominio que el modelo hace cumplir

`check_out` posterior a `check_in` (mínimo 1 noche) · precio `> 0` · número de habitación único por hotel · sin reservas solapadas en una misma habitación · pasaporte con formato `XX-123456`.

### Flujo de trabajo

El proyecto se desarrolla con **TDD estricto**: test que falla primero (RED), código mínimo para pasar (GREEN), triangulación con casos extra. Antes de modificar un archivo, correr su suite para fijar la línea base. Los tests en `tests/` cubren herencia, validaciones, relaciones, `Reserva` y un test de integración end-to-end (`test_integracion.py`) que reconstruye el grafo del `main`.

