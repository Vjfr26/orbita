import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402
import pytest  # noqa: E402

from orbita.musica import FRECUENCIA, TEMAS, Musica, _tabla, componer, midi  # noqa: E402


def test_las_notas():
    assert midi("a4") == 69 and midi("c4") == 60 and midi("c#6") == 85 and midi("a#1") == 34


@pytest.mark.parametrize("nota", ["a1", "e2", "a4", "c6", "c#6", "e6"])
def test_las_ondas_afinan(nota):
    from orbita.musica import _hz

    f = _hz(midi(nota))
    for forma in ("cuadrada", "fina", "triangulo"):
        tabla = _tabla(f, forma, FRECUENCIA)
        cruces = sum(1 for a, b in zip(tabla, tabla[1:] + tabla[:1]) if a < 0 <= b)
        real = cruces * FRECUENCIA / len(tabla)
        cents = 1200 * abs(__import__("math").log2(real / f))
        assert cents < 6, f"{nota} {forma}: {cents:.1f} cents"


@pytest.mark.parametrize("nombre", list(TEMAS))
def test_cada_tema_es_un_bucle_de_ocho_compases(nombre):
    tema = TEMAS[nombre]
    muestras = componer(nombre)
    paso = FRECUENCIA * 60 / tema["bpm"] / 4
    assert len(muestras) == round(8 * 16 * paso)
    pico = max(map(abs, muestras))
    assert 20000 < pico <= 32767 * 0.93, "fuerte, pero sin saturar"
    silencio = sum(1 for m in muestras[: FRECUENCIA // 2] if abs(m) < 50)
    assert silencio < FRECUENCIA // 4, "arranca sonando, no con un hueco"


def test_los_temas_son_distintos():
    a, b, c = (componer(n)[:4000] for n in ("estacion", "combate", "jefe"))
    assert a != b != c != a


class Canal:
    def __init__(self):
        self.sonando = None
        self.historial = []

    def play(self, sonido, loops=0, fade_ms=0):
        self.sonando = sonido
        self.historial.append(("play", sonido, loops))

    def fadeout(self, ms):
        self.historial.append(("fadeout", self.sonando))
        self.sonando = None

    def set_volume(self, v):
        pass


def musica(activa=True):
    m = Musica(activa, generar=False)
    m.canales = [Canal(), Canal()]
    return m


def test_pone_el_tema_cuando_esta_listo_y_funde_al_cambiar():
    m = musica()
    m.poner("estacion")
    assert m.sonando is None, "aún no está compuesto: espera sin cortar nada"
    m.listos = {"estacion": "E", "combate": "C"}
    m.poner("estacion")
    primero = m.canales[0]   # el que suena pasa delante
    assert m.sonando == "estacion" and primero.historial == [("play", "E", -1)]
    m.poner("estacion")
    assert len(primero.historial) == 1, "cada cuadro lo pide, pero sólo suena una vez"
    m.poner("combate")
    segundo = m.canales[0]
    assert segundo is not primero and segundo.sonando == "C"
    assert primero.historial[-1] == ("fadeout", "E"), "el anterior se funde mientras entra el nuevo"
    m.poner(None)
    assert m.sonando is None and all(c.sonando is None for c in m.canales)


def test_callar_y_volver():
    m = musica()
    m.listos = {"jefe": "J"}
    m.poner("jefe")
    assert m.alternar() is False and m.sonando is None
    m.poner("jefe")
    assert m.sonando is None, "callada sigue callada aunque cambie de pantalla"
    assert m.alternar() is True and m.sonando == "jefe"


def test_sin_mezclador_no_falla():
    m = Musica(True, generar=False)
    m.canales = []
    m.poner("estacion")
    assert m.alternar() is False


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("ORBITA_ESPACIO", str(tmp_path / "Orbita"))
    monkeypatch.setenv("ORBITA_PROGRESO", str(tmp_path / "progreso.json"))
    monkeypatch.setenv("ORBITA_GENERADOS", str(tmp_path / "generados"))
    from orbita.ui.app import App
    from orbita.ui.sala import Sala

    monkeypatch.setattr(Sala, "probar", lambda self, contar=True: None)
    yield App()
    pygame.quit()


def tecla(k, mod=0):
    return pygame.event.Event(pygame.KEYDOWN, key=k, mod=mod, unicode="m", scancode=0)


def test_la_m_calla_la_musica_y_se_acuerda(app, tmp_path):
    from orbita.progreso import Progreso

    app.paso(1 / 60, [tecla(pygame.K_m)])
    assert app.musica.activa is False
    assert Progreso.cargar(tmp_path / "progreso.json").ajustes["musica"] is False
    app.abrir_ticket(app.sectores[0].tickets[0])
    app.paso(1 / 60, [tecla(pygame.K_m)])
    assert app.musica.activa is False, "en la sala la m se escribe"
    app.paso(1 / 60, [tecla(pygame.K_m, pygame.KMOD_LCTRL)])
    assert app.musica.activa is True


def test_cada_pantalla_su_tema(app):
    app.paso(1 / 60, [])
    assert app.musica.deseado == "estacion"
    app.abrir_ticket(app.sectores[0].tickets[0])
    app.paso(1 / 60, [])
    assert app.musica.deseado == "combate"
    app.abrir_ticket(app.sectores[0].tickets[-1])
    app.paso(1 / 60, [])
    assert app.musica.deseado == "jefe"
