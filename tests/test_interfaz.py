import os

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("ORBITA_ESPACIO", str(tmp_path / "Orbita"))
    monkeypatch.setenv("ORBITA_PROGRESO", str(tmp_path / "progreso.json"))
    from orbita.ui.app import App

    a = App()
    yield a
    pygame.quit()


def pasos(app, n=30, eventos=()):
    app.paso(1 / 60, list(eventos))
    for _ in range(n):
        app.paso(1 / 60, [])


def test_la_estacion_y_un_ticket_se_dibujan_sin_errores(app):
    pasos(app)
    ticket = app.sectores[0].tickets[0]
    app.abrir_ticket(ticket)
    pasos(app)
    assert app.escena.ticket is ticket
    app.ir_a_estacion()
    pasos(app)


def test_un_ticket_cerrado_no_se_abre_desde_la_lista(app):
    pasos(app)
    fila = app.escena.filas[1]
    pasos(app, 2, [pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=fila.center, button=1)])
    assert app.escena.__class__.__name__ == "Estacion"


def test_intro_abre_el_siguiente_pendiente(app):
    pasos(app)
    pasos(app, 2, [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="\r", scancode=0)])
    assert app.escena.ticket.id == "ORB-101"


def test_sin_tocar_el_archivo_no_hay_estrellas(app):
    import time

    ticket = app.sectores[0].tickets[-1]
    app.abrir_ticket(ticket)
    fin = time.monotonic() + 30
    while app.escena.resultado is None and time.monotonic() < fin:
        pasos(app, 5)
        time.sleep(0.05)
    assert app.escena.resultado.visibles_bien, "la prueba de ejemplo pasa contra el código bueno"
    assert app.escena.mejor == 0 and app.escena.celebracion is None
    assert app.progreso.xp == 0


def test_todo_cabe_en_pantalla(app, monkeypatch):
    from orbita.ui import ticket as pantalla
    from orbita.ui.estacion import Estacion

    monkeypatch.setattr(pantalla.PantallaTicket, "probar", lambda self, contar=True: None)
    for i, sector in enumerate(app.sectores):
        estacion = Estacion(app)
        estacion.sector = i
        app.escena = estacion
        pasos(app, 1)
        assert estacion.filas[-1].bottom <= 752, f"la lista del sector {sector.numero} se sale del panel"
        for ticket in sector.tickets:
            app.abrir_ticket(ticket)
            pasos(app, 1)
            escena = app.escena
            assert escena.fin_de_la_ficha - escena.fin_del_texto >= 80, f"{ticket.id}: el texto no deja sitio a las pruebas"
