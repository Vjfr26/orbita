import os

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from orbita.contenido import cargar_sectores  # noqa: E402
from orbita.pruebas import Prueba, Resultado  # noqa: E402
from orbita.ui.combate import Combate  # noqa: E402
from orbita.ui.jefes import JEFES, CombateJefe, es_jefe, fase_de, jefe  # noqa: E402
from orbita.ui.perfiles import ARMAS, PERFILES  # noqa: E402

ESCENA = pygame.Rect(0, 48, 1280, 288)
NOMBRES = ["test_a", "test_b", "test_c", "test_d", "test_e", "test_x"]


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


def res(bien=(), problema=""):
    """Las seis pruebas del jefe, la última oculta; bien: las que pasan."""
    return Resultado(pruebas=[Prueba(n, n == "test_x", "bien" if n in bien else "mal", "" if n in bien else "esperaba: 1\nsale:     2")
                              for n in NOMBRES] if not problema else [], problema=problema)


def jugar(c, pantalla, segundos=8.0):
    for _ in range(int(segundos * 60)):
        c.actualizar(1 / 60)
        c.dibujar(pantalla, ESCENA, True, False, c.anterior)
        if not c.ocupado and not c.combo:
            break


def ataques(c):
    return sum(1 for tipo, _ in c.acciones if tipo == "atacar")


def test_el_jefe_es_el_ultimo_ticket_de_cada_sector():
    sectores = cargar_sectores()
    assert len(sectores) == len(JEFES) == 10
    for s in sectores:
        assert es_jefe(s.tickets[-1], s)
        assert not any(es_jefe(t, s) for t in s.tickets[:-1])
        assert not es_jefe(s.tickets[-1], None), "en la práctica no hay jefe"
    assert len({j.nombre for j in JEFES.values()}) == 10


def test_las_fases_por_lo_que_le_queda():
    assert [fase_de(v, 6) for v in range(6, -1, -1)] == [1, 1, 2, 2, 3, 3, 3]
    assert fase_de(1, 1) == 1 and fase_de(0, 0) == 1


@pytest.mark.parametrize("sector", range(1, 11))
def test_cada_jefe_se_dibuja_en_todas_sus_fases(sector):
    ficha = JEFES[sector]
    for fase in (1, 2, 3):
        for forma in range(3):
            img = jefe(ficha, 1.3, fase, danio=(fase - 1) / 3, abierta=1.0, forma=forma)
            assert img.get_size() == (ficha.ancho + 2, ficha.alto + 2)
            opacos = pygame.mask.from_surface(img).count()
            assert opacos > ficha.ancho * ficha.alto * 0.25, "que se vea grande, no un borrón"


@pytest.mark.parametrize("sector", range(1, 11))
@pytest.mark.parametrize("arma", [0, 6])
def test_una_pelea_entera_contra_cada_jefe(pantalla, sector, arma):
    sonidos = Mudo()
    perfil = PERFILES[sector]
    c = CombateJefe(perfil, ARMAS[arma], sonidos)
    c.llegar(res())
    assert c.nombres == NOMBRES and len(c.vivas) == 6 and c.fase == 1
    assert [b.nombre for b in c.vivas if b.oculto] == ["test_x"]
    assert ataques(c) == 0, "el primer vistazo no hace daño"
    jugar(c, pantalla, 4)
    assert c.presente and c.entrada >= 1 and "rugido" in sonidos.sonados

    c.llegar(res({"test_a"}))   # quedan 5 de 6: sigue en la fase 1 y ataca una vez
    assert ataques(c) == 1
    jugar(c, pantalla)
    assert c.fase == 1 and c.escudo == 100 - perfil.dano

    c.llegar(res({"test_a", "test_b", "test_c"}))   # quedan 3: se enfada, ataca dos veces y más fuerte
    assert ataques(c) == 2 and c.dano_pendiente() == 2 * (perfil.dano + 2)
    jugar(c, pantalla)
    assert c.fase == 2 and "fase" in sonidos.sonados
    assert c.escudo == 100 - perfil.dano - 2 * (perfil.dano + 2)

    c.llegar(res({"test_a", "test_b", "test_c", "test_d", "test_e"}))   # sólo la oculta: se destapa
    jugar(c, pantalla)
    assert c.fase == 3 and [b.nombre for b in c.vivas] == ["test_x"] and not c.vivas[0].oculto

    c.llegar(res(NOMBRES))
    jugar(c, pantalla)
    assert not c.vivas and not c.presente and not c.ocupado
    assert "jefe_cae" in sonidos.sonados


def test_si_algo_vuelve_a_fallar_el_jefe_vuelve(pantalla):
    c = CombateJefe(PERFILES[1], ARMAS[0], Mudo())
    c.llegar(res())
    jugar(c, pantalla)
    c.llegar(res(NOMBRES))
    jugar(c, pantalla)
    assert not c.presente
    c.llegar(res(set(NOMBRES) - {"test_b"}))
    assert c.presente and c.entrada == 0
    assert [(b.nombre, b.oculto) for b in c.vivas] == [("test_b", False), ("test_x", True)], "la oculta vuelve a ser una sombra"
    jugar(c, pantalla)
    assert c.fase == 3, "con dos trozos de seis, está en las últimas"


def test_si_ya_estaba_resuelto_el_jefe_no_aparece(pantalla):
    c = CombateJefe(PERFILES[2], ARMAS[0], Mudo())
    c.llegar(res(NOMBRES))
    jugar(c, pantalla)
    assert not c.presente and not c.vivas and not c.ocupado


def test_codigo_que_no_arranca_contra_el_jefe(pantalla):
    c = CombateJefe(PERFILES[5], ARMAS[0], Mudo())
    c.llegar(res(problema="Tu código no se puede cargar (x.py, línea 3): SyntaxError"))
    jugar(c, pantalla)
    assert c.presente and c.nombres == ["el código no arranca"]
    c.llegar(res({"test_a"}))
    jugar(c, pantalla)
    assert c.nombres == NOMBRES, "en cuanto arranca, la barra son sus pruebas"
    assert sorted(b.nombre for b in c.vivas) == sorted(set(NOMBRES) - {"test_a"})


def test_nadie_ataca_mientras_cae_del_techo(pantalla):
    c = CombateJefe(PERFILES[1], ARMAS[0], Mudo())
    c.llegar(res())
    jugar(c, pantalla)
    c.llegar(res(NOMBRES))
    jugar(c, pantalla)
    c.llegar(res())   # vuelve todo a fallar: vuelve a entrar y luego ataca
    for _ in range(30):
        c.actualizar(1 / 60)
        assert c.escudo == 100 and c.accion is None
    jugar(c, pantalla)
    assert c.escudo < 100


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("ORBITA_ESPACIO", str(tmp_path / "Orbita"))
    monkeypatch.setenv("ORBITA_PROGRESO", str(tmp_path / "progreso.json"))
    monkeypatch.setenv("ORBITA_GENERADOS", str(tmp_path / "generados"))
    from orbita.ui.app import App
    from orbita.ui.sala import Sala

    monkeypatch.setattr(Sala, "probar", lambda self, contar=True: setattr(self, "ejecuciones", self.ejecuciones + contar))
    yield App()


def test_la_sala_del_ultimo_ticket_trae_al_jefe(app):
    sector = app.sectores[3]
    app.abrir_ticket(sector.tickets[-1])
    assert isinstance(app.escena.combate, CombateJefe) and app.escena.jefe.sector == 4
    app.abrir_ticket(sector.tickets[0])
    assert type(app.escena.combate) is Combate and app.escena.jefe is None
