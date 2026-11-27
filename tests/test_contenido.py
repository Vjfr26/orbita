import shutil
from pathlib import Path

import pytest

from orbita import espacio, pruebas
from orbita.contenido import cargar_sectores

SECTORES = cargar_sectores()
TICKETS = [t for s in SECTORES for t in s.tickets]


@pytest.fixture
def mi_espacio(tmp_path, monkeypatch):
    monkeypatch.setenv("ORBITA_ESPACIO", str(tmp_path / "Orbita"))
    return tmp_path / "Orbita"


def test_hay_contenido_y_los_ids_no_se_repiten():
    assert SECTORES and SECTORES[0].numero == 1
    ids = [t.id for t in TICKETS]
    assert len(ids) == len(set(ids))
    for t in TICKETS:
        assert t.criterios and t.descripcion and t.xp > 0
        assert (t.carpeta / "inicial.py").is_file() and (t.carpeta / "referencia.py").is_file()


def poner(ticket, nombre_en_paquete: str) -> Path:
    carpeta = espacio.preparar(ticket)
    shutil.copy(ticket.carpeta / nombre_en_paquete, espacio.editable(ticket))
    return carpeta


@pytest.mark.parametrize("ticket", [t for t in TICKETS if not t.es_de_pruebas], ids=lambda t: t.id)
def test_la_solucion_de_referencia_pasa_todo(ticket, mi_espacio):
    r = pruebas.ejecutar(ticket, poner(ticket, "referencia.py"))
    assert not r.problema, r.problema
    assert r.visibles_bien and r.ocultas_bien, [(p.nombre, p.mensaje) for p in r.pruebas if not p.bien]
    assert r.de(True), "cada ticket tiene pruebas ocultas"


@pytest.mark.parametrize("ticket", [t for t in TICKETS if not t.es_de_pruebas], ids=lambda t: t.id)
def test_el_codigo_inicial_no_pasa(ticket, mi_espacio):
    r = pruebas.ejecutar(ticket, espacio.preparar(ticket))
    assert not r.visibles_bien


@pytest.mark.parametrize("ticket", [t for t in TICKETS if t.es_de_pruebas], ids=lambda t: t.id)
def test_las_pruebas_de_referencia_pillan_a_todos_los_mutantes(ticket, mi_espacio):
    r = pruebas.ejecutar(ticket, poner(ticket, "referencia.py"))
    assert r.visibles_bien, [(p.nombre, p.mensaje) for p in r.pruebas if not p.bien]
    assert len(r.de(True)) == len(ticket.mutantes()) >= 3
    assert r.ocultas_bien, [p.nombre for p in r.de(True) if not p.bien]


@pytest.mark.parametrize("ticket", [t for t in TICKETS if t.es_de_pruebas], ids=lambda t: t.id)
def test_las_pruebas_iniciales_no_bastan(ticket, mi_espacio):
    r = pruebas.ejecutar(ticket, espacio.preparar(ticket))
    assert r.visibles_bien and not r.ocultas_bien
