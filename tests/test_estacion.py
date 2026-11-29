import os

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from orbita.contenido import ACADEMIA  # noqa: E402
from orbita.ui.estacion import MAPA, PANEL, SALAS, camino, punto, sala_rect, vecina  # noqa: E402


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("ORBITA_ESPACIO", str(tmp_path / "Orbita"))
    monkeypatch.setenv("ORBITA_PROGRESO", str(tmp_path / "progreso.json"))
    monkeypatch.setenv("ORBITA_GENERADOS", str(tmp_path / "generados"))
    from orbita.ui.app import App

    a = App()
    yield a
    pygame.quit()


def pasos(app, n=1, eventos=()):
    app.paso(1 / 60, list(eventos))
    for _ in range(n):
        app.paso(1 / 60, [])


def tecla(k):
    return pygame.event.Event(pygame.KEYDOWN, key=k, mod=0, unicode="", scancode=0)


def clic_en_sala(i):
    r = sala_rect(i)
    pos = (MAPA.x + r.centerx * 4, MAPA.y + r.centery * 4)
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1)


def completar(app, *indices):
    for i in indices:
        for t in app.sectores[i].tickets:
            app.progreso.tickets[t.id] = {"estrellas": 3}


def test_once_salas_que_no_se_pisan_y_caben_en_el_mapa():
    assert SALAS == 11
    rects = [sala_rect(i) for i in range(SALAS)]
    for i, a in enumerate(rects):
        assert a.x >= 0 and a.y >= 0 and a.right <= MAPA.w // 4 and a.bottom <= MAPA.h // 4
        assert not any(a.colliderect(b) for b in rects[i + 1:])


def test_el_camino_va_por_pasillos_y_escaleras():
    ruta = [punto(0)] + camino(0, SALAS - 1)
    assert len(ruta) == SALAS and ruta[-1] == punto(SALAS - 1)
    for (x0, y0), (x1, y1) in zip(ruta, ruta[1:]):
        assert x0 == x1 or y0 == y1, "nunca en diagonal: o pasillo o escalera"
    assert camino(5, 2) == [punto(4), punto(3), punto(2)]
    assert camino(3, 3) == []


def test_las_flechas_llevan_a_la_sala_de_al_lado():
    K = pygame
    assert vecina(0, K.K_RIGHT) == 1 and vecina(0, K.K_LEFT) is None and vecina(0, K.K_DOWN) == 7
    assert vecina(3, K.K_DOWN) == 4 and vecina(4, K.K_UP) == 3
    assert vecina(9, K.K_RIGHT) == 10 and vecina(10, K.K_LEFT) == 9 and vecina(10, K.K_UP) is None
    assert vecina(8, K.K_DOWN) is None


def test_quien_empieza_de_cero_esta_en_la_academia(app):
    pasos(app)
    estacion = app.escena
    assert estacion.sala == 0 and estacion.sector == ACADEMIA
    assert len(estacion.filas) == len(app.academia.tickets) == 24
    assert all(r.bottom <= PANEL.bottom for r in estacion.filas)
    pasos(app, 2, [tecla(pygame.K_RETURN)])
    assert app.escena.ticket.id == "ACA-101"


def test_quien_ya_sabe_se_va_al_sector_1(app):
    pasos(app)
    pasos(app, 1, [tecla(pygame.K_RIGHT)])
    assert app.escena.sector == 0
    pasos(app, 2, [tecla(pygame.K_RETURN)])
    assert app.escena.ticket.id == "ORB-101", "la Academia no cierra el paso al sector 1"


def test_con_la_campana_empezada_sale_en_el_sector_1(app):
    from orbita.ui.estacion import Estacion

    app.progreso.tickets[app.sectores[0].tickets[0].id] = {"estrellas": 2}
    assert Estacion(app).sala == 1


def test_una_sala_cerrada_no_deja_pasar(app):
    pasos(app)
    estacion = app.escena
    pasos(app, 2, [clic_en_sala(2)])
    assert estacion.sala == 0 and not estacion.ruta and estacion.cerrada[0] == 2


def test_el_robot_va_andando_a_la_sala_y_el_panel_la_sigue(app):
    completar(app, 0, 1)
    pasos(app)
    estacion = app.escena
    pasos(app, 1, [clic_en_sala(3)])
    assert estacion.sector == 2 and len(estacion.filas) == len(app.sectores[2].tickets)
    assert estacion.robot != list(punto(3)), "no se teletransporta"
    vio_andar = False
    for _ in range(300):
        pasos(app, 0)
        vio_andar |= estacion.estado_robot == "andar"
    assert vio_andar and estacion.robot == list(punto(3)) and estacion.en == 3
    pasos(app, 1, [tecla(pygame.K_LEFT)])
    assert estacion.sector == 1
    app.progreso.tickets.pop(app.sectores[1].tickets[0].id)
    pasos(app, 2, [tecla(pygame.K_RETURN)])
    assert app.escena.ticket is app.sectores[1].tickets[0]


def test_bajar_por_la_escalera(app):
    completar(app, 0, 1, 2)
    pasos(app)
    estacion = app.escena
    estacion.ir_a(4)
    estados = set()
    for _ in range(500):
        pasos(app, 0)
        estados.add(estacion.estado_robot)
    assert {"andar", "subir"} <= estados and estacion.en == 4


def test_al_volver_de_un_ticket_el_robot_esta_en_su_sala(app):
    completar(app, 0, 1, 2, 3)
    app.abrir_ticket(app.sectores[4].tickets[0])
    pasos(app)
    app.ir_a_estacion()
    pasos(app)
    assert app.escena.sector == 4 and app.escena.robot == list(punto(5)) and not app.escena.ruta


def test_al_volver_de_una_leccion_esta_en_la_academia(app):
    completar(app, 0)
    app.abrir_ticket(app.academia.tickets[0])
    pasos(app)
    app.ir_a_estacion()
    pasos(app)
    assert app.escena.sala == 0 and app.escena.robot == list(punto(0))


def test_cambiar_de_idea_a_medio_camino(app):
    completar(app, 0, 1, 2, 3)
    pasos(app)
    estacion = app.escena
    estacion.ir_a(5)
    pasos(app, 40)
    estacion.ir_a(0)
    for _ in range(700):
        pasos(app, 0)
    assert estacion.robot == list(punto(0)) and estacion.en == 0
