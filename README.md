# Reservas de Hotel — versión Python

Modelo de dominio **educativo** de reservas de hotel, conversión a Python de un proyecto
de POO escrito originalmente en Java. Muestra de forma explícita los tipos de relación
entre objetos —herencia, asociación, agregación, composición, clase asociativa y
cardinalidad— usando mecanismos del lenguaje (properties, `ABC`, enums, `__eq__`/`__hash__`,
sincronización bidireccional), sin frameworks ni dependencias externas.

> El proyecto Java original se referencia como `../src`, pero no está incluido en este
> checkout. La intención del repositorio es **pedagógica**: por eso la validación, las
> relaciones y la inmutabilidad se escriben "a mano" en lugar de usar dataclasses/ORM.

## Requisitos

Python **3.8+**. Sólo **biblioteca estándar** (`enum`, `abc`, `re`, `datetime`, `decimal`).
Sin dependencias de runtime.

## Ejecutar

```bash
python main.py        # arma un grafo de objetos de ejemplo y lo imprime
```

## Pruebas y lint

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

## Estructura del proyecto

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

## Documentación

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

## Modelo de dominio (relaciones)

- **Herencia:** `Persona` (abstracta) → `Cliente`, `Empleado`.
- **Agregación 1-N bidireccional:** `Ciudad` ↔ `Hotel` (un hotel puede mudarse de ciudad).
- **Composición 1-N bidireccional:** `Hotel` ↔ `Habitacion`.
- **1-1 bidireccional:** `Empleado` ↔ `Legajo`.
- **0..1 unidireccional:** `Cliente` → `Pasaporte`.
- **1-N unidireccional:** `Hotel` → `Empleado`.
- **Clase asociativa N-N:** `Reserva` entre `Cliente` y `Habitacion` (fechas, precio).

Detalle visual en [`diagramas.md`](diagramas.md).

## Reglas de dominio (validaciones)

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

## Excepciones de dominio (`errores.py`)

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

## Equivalencias Java → Python

| Java | Python |
|------|--------|
| `abstract class` | `ABC` + guarda en `__init__` |
| `enum` | `enum.Enum` (con `__str__` → nombre) |
| `LocalDate` / `BigDecimal` | `datetime.date` / `decimal.Decimal` |
| `equals` / `hashCode` | `__eq__` / `__hash__` |
| `toString` | `__str__` / `__repr__` |
| `Collections.unmodifiableList` | getter que devuelve una copia (`list(...)`) |
| getters/setters | `@property` y setters |

## Decisiones de la conversión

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

## Calidad y estilo

- **Type hints** en todas las entidades vía `from __future__ import annotations` + bloques
  `TYPE_CHECKING`: las anotaciones quedan como strings (PEP 563), evitan imports circulares
  y conservan compatibilidad con Python 3.8+.
- **`__repr__`** en cada entidad (`__repr__ = __str__`) para que imprimir listas de objetos
  sea legible.
- **Encapsulamiento**: `Ciudad` no expone su lista interna; la pertenencia hotel-ciudad se
  coordina en un único punto (`Hotel.ciudad` → `Ciudad._vincular_hotel`/`_desvincular_hotel`).
- **Copias defensivas**: los getters de colecciones devuelven `list(...)` (sólo lectura).
- **Desarrollo con TDD** y documentación verificada contra el código.
