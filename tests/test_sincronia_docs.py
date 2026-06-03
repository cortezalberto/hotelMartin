"""Guardián de sincronía documentación ↔ código.

Valida que cada test referenciado en los documentos de dominio (`usuario.md`,
`casos.md`) exista realmente en la suite. Si alguien borra o renombra un test, o
cita uno inexistente, este test falla y delata el drift — sin depender de una
auditoría manual.

Una referencia es válida si coincide con:
  - el nombre de una función `test_*` de `tests/`, o
  - el "stem" de un archivo de test (p. ej. `test_reserva` por `test_reserva.py`),
    porque los docs también citan archivos completos (`tests/test_reserva.py`).
"""
import ast
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
DOCS = ["usuario.md", "casos.md", "reglas.md"]

_REF = re.compile(r"test_[a-z0-9_]+")


def _nombres_reales():
    """Funciones test_* y stems de archivos de test presentes en tests/."""
    funciones, modulos = set(), set()
    for py in TESTS_DIR.glob("test_*.py"):
        modulos.add(py.stem)
        arbol = ast.parse(py.read_text(encoding="utf-8"))
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.FunctionDef) and nodo.name.startswith("test_"):
                funciones.add(nodo.name)
    return funciones | modulos


def _citados(doc_path):
    return set(_REF.findall(doc_path.read_text(encoding="utf-8")))


@pytest.mark.parametrize("doc", DOCS)
def test_referencias_de_test_en_doc_existen(doc):
    doc_path = ROOT / doc
    assert doc_path.exists(), f"No se encontró el documento {doc}"

    validos = _nombres_reales()
    citados = _citados(doc_path)

    # Sanity: el doc debe citar tests (si no, el parseo o el doc están mal).
    assert citados, f"{doc} no referencia ningún test — ¿documento vacío o regex rota?"

    inexistentes = sorted(citados - validos)
    assert not inexistentes, (
        f"{doc} cita tests que no existen en la suite: {inexistentes}. "
        f"Actualizá el doc o restaurá el test (drift de sincronía)."
    )
