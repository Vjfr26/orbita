import shutil
from pathlib import Path

import pytest

from orbita import espacio, pruebas
from orbita.contenido import cargar_academia, cargar_sectores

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


ACADEMIA = cargar_academia()
LECCIONES = ACADEMIA.tickets


def test_la_academia_tiene_sus_cuatro_bloques_de_seis():
    assert len(LECCIONES) == 24 and len(ACADEMIA.bloques) == 4
    assert [len(ACADEMIA.del_bloque(b)) for b in range(1, 5)] == [6, 6, 6, 6]
    ids = [t.id for t in LECCIONES]
    assert len(set(ids)) == 24 and not set(ids) & {t.id for t in TICKETS}
    for t in LECCIONES:
        leccion = ACADEMIA.lecciones[t.id]
        assert t.sector == -1 and t.criterios and t.descripcion and leccion.pasos and leccion.reto
        assert {zona for _, zona in leccion.pasos} <= {"", "escena", "mision", "consola", "editor"}


@pytest.mark.parametrize("ticket", LECCIONES, ids=lambda t: t.id)
def test_cada_leccion_se_puede_aprobar_y_no_empieza_aprobada(ticket, mi_espacio):
    r = pruebas.ejecutar(ticket, espacio.preparar(ticket))
    assert not r.visibles_bien, "el código inicial no pasa"
    r = pruebas.ejecutar(ticket, poner(ticket, "referencia.py"))
    assert not r.problema, r.problema
    assert r.visibles_bien and r.ocultas_bien, [(p.nombre, p.mensaje) for p in r.pruebas if not p.bien]


@pytest.mark.parametrize("ticket", LECCIONES, ids=lambda t: t.id)
def test_cada_ejemplo_se_ejecuta_y_escribe_algo(ticket, mi_espacio):
    espacio.preparar(ticket)
    salida = pruebas.ejecutar_programa(espacio.ejemplo(ticket), ACADEMIA.lecciones[ticket.id].entrada)
    assert not salida.error and salida.texto.strip()


def test_lo_que_dice_luna_cabe_en_su_caja():
    import os

    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    import pygame

    from orbita.ui import pixel as px
    from orbita.ui.sala import _envolver_parrafos
    from orbita.ui.tema import ANCHO

    pygame.init()
    px.letra.cache_clear()
    try:
        for t in LECCIONES:
            leccion = ACADEMIA.lecciones[t.id]
            for texto in [x for x, _ in leccion.pasos] + [leccion.reto]:
                assert len(_envolver_parrafos(texto, px.letra(24), ANCHO - 440)) <= 3, (t.id, texto)
            assert px.letra(22).size(t.titulo)[0] <= 146, f"{t.id}: el título no cabe en el panel"
    finally:
        pygame.quit()
