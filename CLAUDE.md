# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Qué es este proyecto

Modelo de dominio de **reservas de hotel** escrito en POO con Python, **conversión educativa de un proyecto Java** (el README lo referencia como `../src`, que no está presente en este checkout). El objetivo es *enseñar* relaciones entre objetos (herencia, asociación, agregación, composición, clase asociativa, cardinalidad) usando mecanismos crudos del lenguaje: `@property`/setters, `ABC`, `__eq__`/`__hash__`, `__str__`, enums.

Esto define la regla más importante del repo: **la intención es pedagógica.** No migres las entidades a `@dataclass`, Pydantic, attrs ni ORMs — eso taparía justamente lo que el proyecto existe para mostrar (validación a mano, properties, sincronización bidireccional explícita). Solo stdlib, sin dependencias externas. Target Python 3.8+.

## Comandos

```bash
python main.py                                   # arma el grafo de ejemplo y lo imprime
python -m pytest                                 # suite completa (config en pyproject.toml)
python -m pytest tests/test_reserva.py           # un archivo
python -m pytest tests/test_reserva.py::test_igualdad_ignora_el_precio  # un solo test
python -m pytest -k solap                         # tests por palabra clave
python -m ruff check .                            # lint (config en pyproject.toml)
```

`ruff` está instalado y la suite pasa limpia (`All checks passed!`). `mypy` **no** está instalado en este entorno, así que los type hints sirven para IDE/legibilidad, no para chequeo en CI. No hay paso de build (es código fuente puro, sin empaquetar).

## Arquitectura

Todo el dominio vive en el paquete `entidades/` (un módulo por clase). `main.py` es solo un script de demostración que construye un grafo de objetos. Las relaciones entre entidades **son** la arquitectura — entenderlas requiere leer varios archivos juntos:

- **Herencia:** `Persona` (ABC, no instanciable) → `Cliente`, `Empleado`.
- **Agregación 1-N bidireccional:** `Ciudad` ↔ `Hotel`. Un hotel puede mudarse de ciudad.
- **Composición 1-N bidireccional:** `Hotel` ↔ `Habitacion` (se crean vía `Hotel.crear_habitacion`, nunca instanciando `Habitacion` directo).
- **1-1 bidireccional:** `Empleado` ↔ `Legajo`.
- **1-1 unidireccional opcional (0..1):** `Cliente` → `Pasaporte`.
- **1-N unidireccional:** `Hotel` → `Empleado` (el empleado no conoce su hotel).
- **Clase asociativa N-N:** `Reserva` vincula `Cliente` ↔ `Habitacion` con datos propios (fechas, precio).

`errores.py` define la jerarquía de excepciones de dominio y `_validacion.py` el helper de validación compartido.

## Convenciones críticas (no obvias — respetarlas al editar)

- **Sincronización bidireccional con guarda de identidad.** Los setters de relaciones bidireccionales (`Empleado.legajo`, `Legajo.empleado`, `Hotel.ciudad`) deben: setear el campo propio PRIMERO, luego desvincular al socio anterior, luego enlazar el nuevo. La guarda `is not` es lo que corta la recursión mutua entre los dos setters. **Ambos lados deben desvincular al anterior** — si solo un lado lo hace, reasignar desde el otro lado deja un socio colgado (fue un bug real).

- **`Reserva` es de dos fases:** se construye y LUEGO se llama `.asignar()`, que la registra en cliente y habitación. Una `Reserva` recién construida existe pero no está enlazada. `asignar()` además **rechaza solapamiento de fechas** en la misma habitación (check-out exclusivo: reservas consecutivas no se pisan).

- **`Reserva.__eq__`/`__hash__` excluyen el precio** a propósito (igual que el Java original). Dos reservas con mismo cliente/habitación/fechas y distinto precio son iguales.

- **`Ciudad` no expone su lista interna.** La pertenencia hotel-ciudad se muta en un ÚNICO lugar: el setter `Hotel.ciudad`, que delega en `Ciudad._vincular_hotel`/`_desvincular_hotel`. No manipular `Ciudad._hoteles` desde afuera.

- **Getters de colecciones devuelven copias** (`list(self._xxx)`) — equivalente a `Collections.unmodifiableList`. No romper esto.

- **Type hints:** `from __future__ import annotations` + bloque `TYPE_CHECKING` para referencias cruzadas entre entidades (evita imports circulares). Enums y helpers se importan directo.

- **`__repr__ = __str__`** en cada entidad, para que imprimir listas de objetos sea legible.

- **Validación:** texto no vacío vía `exigir_texto()` de `_validacion.py`; los errores de dominio (`DominioError` y subclases en `errores.py`) **heredan de `ValueError`**, así que capturar `ValueError` sigue funcionando.

## Reglas de dominio que el modelo hace cumplir

`check_out` posterior a `check_in` (mínimo 1 noche) · precio `> 0` · número de habitación único por hotel · sin reservas solapadas en una misma habitación · pasaporte con formato `XX-123456`.

## Flujo de trabajo

El proyecto se desarrolla con **TDD estricto**: test que falla primero (RED), código mínimo para pasar (GREEN), triangulación con casos extra. Antes de modificar un archivo, correr su suite para fijar la línea base. Los tests en `tests/` cubren herencia, validaciones, relaciones, `Reserva` y un test de integración end-to-end (`test_integracion.py`) que reconstruye el grafo del `main`.
