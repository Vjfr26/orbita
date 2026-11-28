import os

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from orbita.contenido import cargar_sectores  # noqa: E402
from orbita.progreso import RANGOS  # noqa: E402
from orbita.pruebas import Prueba, Resultado  # noqa: E402
from orbita.ui.combate import Combate  # noqa: E402
from orbita.ui.perfiles import ARMAS, PERFILES, arma_de, perfil_de  # noqa: E402

ESCENA = pygame.Rect(0, 48, 1280, 288)


class Mudo:
    def __init__(self):
        self.sonados = []

    def sonar(self, nombre):
        self.sonados.append(nombre)


@pytest.fixture(autouse=True)
def pantalla():
    from orbita.ui import pixel as px

    pygame.init()
    px.letra.cache_clear()
    yield pygame.display.set_mode((1280, 800))
    pygame.quit()


def res(*ps):
    return Resultado(pruebas=[Prueba(n, o, "bien" if b else "mal", "" if b else "esperaba: 1\nsale:     2") for n, o, b in ps])


def jugar(c, pantalla, segundos=6.0):
    for _ in range(int(segundos * 60)):
        c.actualizar(1 / 60)
        c.dibujar(pantalla, ESCENA, True, False, c.anterior)
        if not c.ocupado and not c.combo:
            break


def test_cada_sector_tiene_su_pelea_y_crece():
    tamanos = [PERFILES[n].tam for n in range(1, 11)]
    danos = [PERFILES[n].dano for n in range(1, 11)]
    assert tamanos == sorted(tamanos) and tamanos[-1] > tamanos[0] * 2
    assert danos == sorted(danos)
    assert len({PERFILES[n].escenario for n in PERFILES}) == 10
    assert len({PERFILES[n].habilidad for n in PERFILES}) == 10


def test_perfil_de_la_practica_por_su_tema():
    sectores = cargar_sectores()
    assert perfil_de(4).escenario == "almacen"
    assert perfil_de(0, "Clases", sectores).sector == 6
    assert perfil_de(0, "nada", sectores).sector == 1


def test_un_arma_mejor_en_cada_rango():
    assert [arma_de(minimo)[0] for minimo, _ in RANGOS] == [a[0] for a in ARMAS]
    assert arma_de(0)[0] == "Láser" and arma_de(10**6)[0] == "Tormenta orbital"


@pytest.mark.parametrize("sector", range(1, 11))
@pytest.mark.parametrize("arma", [0, 3, 6])
def test_un_combate_completo_en_cada_sector(pantalla, sector, arma):
    perfil = PERFILES[sector]
    c = Combate(perfil, ARMAS[arma], Mudo())
    c.llegar(res(("test_a", False, False), ("test_b", False, False), ("test_c", False, False), ("test_x", True, False)))
    jugar(c, pantalla, 3)
    assert sum(b.vivo for b in c.bichos) == 4
    c.llegar(res(("test_a", False, True), ("test_b", False, True), ("test_c", False, False), ("test_x", True, False)))
    jugar(c, pantalla)
    vivos = sorted(b.nombre for b in c.bichos if b.vivo)
    assert vivos == ["test_c", "test_x"]
    assert c.escudo == 100 - perfil.dano
    c.llegar(res(("test_a", False, True), ("test_b", False, True), ("test_c", False, True), ("test_x", True, True)))
    jugar(c, pantalla)
    assert not [b for b in c.bichos if b.vivo]


def test_la_coraza_aguanta_un_laser_y_el_robot_vuelve_a_disparar(pantalla):
    sonidos = Mudo()
    c = Combate(PERFILES[3], ARMAS[0], sonidos)
    c.llegar(res(("test_a", False, False)))
    jugar(c, pantalla, 3)
    c.llegar(res(("test_a", False, True)))
    jugar(c, pantalla)
    assert not c.bichos[0].vivo
    assert sonidos.sonados.count("disparo") == 2 and "metal" in sonidos.sonados


def test_al_dividirse_salen_crias_y_caer_dos_es_combo(pantalla):
    c = Combate(PERFILES[6], ARMAS[0], Mudo())
    c.llegar(res(("test_a", False, False), ("test_b", False, False)))
    jugar(c, pantalla, 3)
    c.llegar(res(("test_a", False, True), ("test_b", False, True)))
    vistas_sueltas = vio_combo = False
    for _ in range(400):
        c.actualizar(1 / 60)
        c.dibujar(pantalla, ESCENA, True, False, c.anterior)
        vistas_sueltas |= bool(c.sueltas)
        vio_combo |= bool(c.combo)
    assert vistas_sueltas and vio_combo


def test_el_asedio_acerca_a_los_saltadores(pantalla):
    c = Combate(PERFILES[4], ARMAS[0], Mudo())
    c.llegar(res(("test_a", False, False)))
    jugar(c, pantalla, 3)
    antes = c.bichos[0].destino
    c.llegar(res(("test_a", False, False)))
    jugar(c, pantalla)
    assert c.bichos[0].destino < antes
