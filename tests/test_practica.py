import os
import random
from datetime import date

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from orbita import espacio, generador, practica, pruebas  # noqa: E402
from orbita.contenido import cargar_sectores  # noqa: E402
from orbita.progreso import Progreso  # noqa: E402

SECTORES = cargar_sectores()


@pytest.fixture(autouse=True)
def aparte(tmp_path, monkeypatch):
    monkeypatch.setenv("ORBITA_ESPACIO", str(tmp_path / "Orbita"))
    monkeypatch.setenv("ORBITA_GENERADOS", str(tmp_path / "generados"))
    monkeypatch.setenv("ORBITA_PROGRESO", str(tmp_path / "progreso.json"))


@pytest.mark.parametrize("plantilla", list(generador.PLANTILLAS))
@pytest.mark.parametrize("semilla", [0, 1, 2])
def test_cada_ejercicio_generado_se_puede_resolver(plantilla, semilla):
    e = generador.generar(plantilla, semilla)
    sesion = practica.sesion_generada(plantilla, semilla, "generado", f"GEN-{plantilla}-{semilla}")
    carpeta = espacio.preparar(sesion.ticket)
    r = pruebas.ejecutar(sesion.ticket, carpeta)
    assert not r.visibles_bien, "el código de partida no puede pasar"
    espacio.editable(sesion.ticket).write_text(e.referencia, encoding="utf-8")
    r = pruebas.ejecutar(sesion.ticket, carpeta)
    assert not r.problema, r.problema
    assert r.ocultas_bien, [(p.nombre, p.mensaje) for p in r.pruebas if not p.bien]


def test_la_misma_semilla_da_el_mismo_ejercicio():
    for plantilla in generador.PLANTILLAS:
        a, b = generador.generar(plantilla, 42), generador.generar(plantilla, 42)
        assert a == b


def test_el_reto_del_dia_es_el_mismo_todo_el_dia_y_cambia_al_siguiente():
    temas = [s.nombre for s in SECTORES[:5]]
    hoy = date(2026, 11, 27)
    a, b = practica.reto_del_dia(hoy, temas), practica.reto_del_dia(hoy, temas)
    assert a.ticket.id == b.ticket.id == "DIA-20261127" and a.plantilla == b.plantilla and a.semilla == b.semilla
    manana = practica.reto_del_dia(date(2026, 11, 28), temas)
    assert (manana.plantilla, manana.semilla) != (a.plantilla, a.semilla)
    assert generador._tema_de(a.plantilla) in temas


def test_el_reto_guardado_no_cambia_aunque_se_abran_temas():
    hoy = date(2026, 11, 27)
    guardado = {"plantilla": "tabla", "semilla": 7}
    assert practica.reto_del_dia(hoy, ["Bucles y listas"], guardado).plantilla == "tabla"


def test_la_practica_da_xp_una_vez_y_queda_en_el_historial(tmp_path):
    p = Progreso.cargar(tmp_path / "progreso.json")
    hoy = date(2026, 11, 27)
    dia = practica.reto_del_dia(hoy, ["Bucles y listas"])
    r = p.completar_practica(dia, 3, 100, 1, hoy)
    assert r.xp == practica.XP_POR_MODO["dia"] and "Reto del día" in r.logros
    assert p.completar_practica(dia, 3, 90, 1, hoy).xp == 0
    assert p.racha == 1 and p.ultimo_dia == hoy.isoformat()
    assert [h["modo"] for h in p.historial] == ["dia", "dia"]
    assert p.tickets == {}, "la práctica no se mezcla con los tickets de la campaña"
    otra = Progreso.cargar(tmp_path / "progreso.json")
    assert otra.estrellas(dia.ticket) == 3 and otra.xp == p.xp


def test_repasar_un_ticket_no_toca_su_solucion():
    ticket = SECTORES[0].tickets[0]
    carpeta = espacio.preparar(ticket)
    espacio.editable(ticket).write_text("# mi solución\n", encoding="utf-8")
    sesion = practica.repaso(ticket, SECTORES[0].nombre, date(2026, 11, 27))
    otra = espacio.preparar(sesion.ticket)
    assert otra != carpeta
    assert espacio.leer_codigo(sesion.ticket) == ticket.leer("inicial.py")
    assert espacio.leer_codigo(ticket) == "# mi solución\n"


def test_dominio_y_que_repasar():
    tickets = {t.id: {"estrellas": 3, "mejor_segundos": 60, "ejecuciones": 1} for t in SECTORES[0].tickets}
    tickets[SECTORES[1].tickets[0].id] = {"estrellas": 1, "mejor_segundos": 9999, "ejecuciones": 12}
    d = practica.dominio(SECTORES, tickets, [])
    assert d["Arranque"] == (1.0, 8)
    assert d["Bucles y listas"][0] < 0.3
    assert practica.para_repasar(SECTORES, tickets, 1)[0][0].id == SECTORES[1].tickets[0].id


@pytest.fixture
def app():
    from orbita.ui.app import App

    a = App()
    yield a
    pygame.quit()


def pasos(app, n=3, eventos=()):
    app.paso(1 / 60, list(eventos))
    for _ in range(n):
        app.paso(1 / 60, [])


def test_de_la_estacion_a_la_practica_y_vuelta(app, monkeypatch):
    from orbita.ui import ticket as pantalla

    monkeypatch.setattr(pantalla.PantallaTicket, "probar", lambda self, contar=True: None)
    pasos(app)
    pasos(app, 2, [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p, mod=0, unicode="p", scancode=0)])
    assert app.escena.__class__.__name__ == "PantallaPractica"
    pasos(app, 2, [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_d, mod=0, unicode="d", scancode=0)])
    assert app.escena.sesion.modo == "dia"
    pasos(app, 2, [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, mod=0, unicode="\x1b", scancode=0)])
    assert app.escena.__class__.__name__ == "PantallaPractica"
    pasos(app, 2, [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_g, mod=0, unicode="g", scancode=0)])
    assert app.escena.sesion.modo == "generado"
    app.ir_a_practica()
    pasos(app)
    assert app.escena.pendiente is not None, "el generado sin terminar se puede seguir"


def test_los_ejercicios_generados_caben_en_pantalla(app, monkeypatch):
    from orbita.ui import ticket as pantalla

    monkeypatch.setattr(pantalla.PantallaTicket, "probar", lambda self, contar=True: None)
    azar = random.Random(3)
    for plantilla in generador.PLANTILLAS:
        for _ in range(6):
            semilla = azar.randrange(100_000)
            app.abrir_sesion(practica.sesion_generada(plantilla, semilla, "generado", f"GEN-{semilla}"))
            pasos(app, 1)
            escena = app.escena
            assert escena.fin_de_la_ficha - escena.fin_del_texto >= 80, f"{plantilla} {semilla}: no deja sitio a las pruebas"
