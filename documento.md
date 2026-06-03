# Documento del Proyecto — Reservas de Hotel (versión Python)

> **Nota de honestidad (importante).** Este documento **no agrega información nueva ni
> inventa objetivos**: sintetiza el propósito y el alcance que ya están presentes en
> `README.md`, `descripcion.txt`, `Explicacion Relaciones`, `CLAUDE.md`, el código de
> `entidades/` y los documentos `usuario.md` / `casos.md`. La misión y la visión
> **articulan el propósito educativo declarado** en esas fuentes; no describen metas
> comerciales, plazos, métricas ni roles que el proyecto no tiene.

---

## Misión

Modelar el dominio de **reservas de hotel** aplicando los conceptos fundamentales de
la **Programación Orientada a Objetos** (herencia, asociación, agregación, composición,
clase asociativa y cardinalidad), como **conversión a Python de un proyecto educativo
escrito originalmente en Java**, usando únicamente la biblioteca estándar.

*(Base: `README.md` — "Conversión a Python del proyecto educativo de POO en Java… Modela
el dominio de reservas de hotel mostrando herencia, asociación, agregación, composición y
cardinalidad"; `descripcion.txt` — "El sistema modela el dominio de reservas de hotel
utilizando los conceptos fundamentales de POO y diferentes tipos de relaciones entre clases".)*

## Visión

Ser un ejemplo de referencia **claro y correcto** de modelado de un dominio con POO en
Python: un código que enseña los tipos de relación entre objetos de forma explícita
(properties, `ABC`, enums, `__eq__`/`__hash__`, sincronización bidireccional), con sus
reglas de negocio verificadas por pruebas y su documentación en sincronía con el código.

*(Base: el carácter pedagógico declarado en `CLAUDE.md` — "modelo de dominio educativo…
la intención es pedagógica"; la tabla de equivalencias Java→Python del `README.md`; y el
flujo de trabajo con TDD y documentación trazable establecido en el repositorio.)*

## Objetivo general

Representar, mediante clases Python, un sistema de gestión de hoteles que muestre cómo
interactúan personas, clientes, empleados, reservas, habitaciones, hoteles y ciudades,
y las relaciones de cardinalidad entre ellos.

*(Base: `Explicacion Relaciones` — "El código representa un sistema de gestión de hoteles
con clases para modelar personas, clientes, empleados, reservas, habitaciones, hoteles y
ciudades. Las relaciones entre estas clases definen cómo interactúan…".)*

## Objetivos específicos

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

## Alcance (qué incluye el proyecto)

- Las **entidades del dominio** y sus relaciones, en el paquete `entidades/`.
- Las **validaciones y reglas de negocio** enumeradas en los objetivos específicos.
- Un **script de demostración** (`main.py`) que arma un grafo de objetos de ejemplo y lo imprime.
- Una **suite de pruebas** en `pytest` (69 casos al momento de escribir) que cubre herencia,
  validaciones, relaciones, `Reserva` e integración end-to-end, además de un test que valida
  la sincronía entre la documentación y el código.
- **Documentación del proyecto:** `README.md`, `descripcion.txt`, `Explicacion Relaciones`,
  `CLAUDE.md`, `usuario.md`, `casos.md` y este documento.

## Límites (qué NO incluye — fuera de alcance)

Las siguientes funcionalidades **no existen** en el modelo actual (en sincronía con el código,
según lo ya documentado en `usuario.md` y `casos.md`):

- **Sin interfaz de usuario ni API** (es un modelo de dominio, no una aplicación ejecutable de cara al usuario).
- **Sin persistencia** (base de datos o archivos).
- **Sin pagos ni facturación.**
- **Sin cancelar o eliminar reservas**, ni modificar fechas/precio de una reserva ya creada (inmutable por convención).
- **Sin dar de baja habitaciones ni empleados** de un hotel.
- **Sin consulta de disponibilidad** de habitaciones por fecha (solo se valida el solapamiento al asignar una reserva).
- El **setter de pasaporte no valida**: el formato se controla únicamente al construir `Pasaporte`.

## Restricciones técnicas

- **Lenguaje:** Python, objetivo **3.8+**.
- **Dependencias:** únicamente la **biblioteca estándar** (`enum`, `abc`, `re`, `datetime`,
  `decimal`); sin dependencias externas de runtime.
- **Herramientas de desarrollo presentes en el entorno:** `pytest` y `ruff`. (`mypy` no está
  instalado; los type hints sirven para IDE y legibilidad.)

---

### Base documental (fuentes, para trazabilidad)

| Fuente | Aporta |
|--------|--------|
| `README.md` | Propósito (conversión educativa Java→Python), requisitos, equivalencias, decisiones de conversión |
| `descripcion.txt` | Conceptos de POO y descripción de cada relación |
| `Explicacion Relaciones` | Herencia, asociación y cardinalidades en detalle |
| `CLAUDE.md` | Carácter pedagógico y convenciones del proyecto |
| `entidades/` (código) | Implementación real de entidades, relaciones y validaciones |
| `usuario.md` / `casos.md` | Reglas de dominio y alcance/no-alcance ya verificados contra el código |
