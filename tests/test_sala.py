import os

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from orbita.pruebas import Prueba, Resultado  # noqa: E402
from orbita.ui.editor import Editor, colorear  # noqa: E402


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("ORBITA_ESPACIO", str(tmp_path / "Orbita"))
    monkeypatch.setenv("ORBITA_PROGRESO", str(tmp_path / "progreso.json"))
    monkeypatch.setenv("ORBITA_GENERADOS", str(tmp_path / "generados"))
    from orbita.ui.app import App
    from orbita.ui.sala import Sala

    monkeypatch.setattr(Sala, "probar", lambda self, contar=True: setattr(self, "ejecuciones", self.ejecuciones + contar))
    a = App()
    yield a
    pygame.quit()


@pytest.fixture
def editor(tmp_path):
    pygame.init()
    ruta = tmp_path / "saludo.py"
    ruta.write_text("def saludo(nombre):\n    return 'Hola'\n", encoding="utf-8")
    yield Editor(pygame.Rect(0, 0, 700, 400), ruta)
    pygame.quit()


def tecla(k, mod=0):
    return pygame.event.Event(pygame.KEYDOWN, key=k, mod=mod, unicode="", scancode=0)


def pasos(app, n=1, eventos=()):
    app.paso(1 / 60, list(eventos))
    for _ in range(n):
        app.paso(1 / 60, [])


# Editor

def test_escribir_con_sangria_y_guardar(editor):
    editor.fila, editor.col = 0, len(editor.lineas[0])
    editor.nueva_linea()
    assert editor.lineas[1] == "    " and editor.col == 4
    editor.evento(pygame.event.Event(pygame.TEXTINPUT, text="x = 1  # ñandú"))
    assert editor.sucio
    assert editor.evento(tecla(pygame.K_s, pygame.KMOD_CTRL)) == "guardar"
    editor.guardar()
    assert editor.ruta.read_text(encoding="utf-8") == "def saludo(nombre):\n    x = 1  # ñandú\n    return 'Hola'\n"
    assert not editor.sucio


def test_borrar_la_sangria_de_golpe_y_deshacer(editor):
    editor.fila, editor.col = 1, 4
    editor.borrar_atras()
    assert editor.lineas[1] == "return 'Hola'"
    editor.evento(tecla(pygame.K_z, pygame.KMOD_CTRL))
    assert editor.lineas[1] == "    return 'Hola'"
    editor.evento(tecla(pygame.K_y, pygame.KMOD_CTRL))
    assert editor.lineas[1] == "return 'Hola'"


def test_seleccionar_y_sangrar_y_comentar(editor):
    editor.ancla, editor.fila, editor.col = (0, 0), 1, 3
    editor.sangrar()
    assert editor.lineas == ["    def saludo(nombre):", "        return 'Hola'"]
    editor.sangrar(menos=True)
    editor.comentar()
    assert editor.lineas == ["# def saludo(nombre):", "    # return 'Hola'"]
    editor.comentar()
    assert editor.lineas == ["def saludo(nombre):", "    return 'Hola'"]


def test_pegar_varias_lineas_sustituye_la_seleccion(editor):
    editor.ancla, editor.fila, editor.col = (1, 11), 1, 17
    editor.insertar("f'Hola, {nombre}!'\n# fin")
    assert editor.lineas == ["def saludo(nombre):", "    return f'Hola, {nombre}!'", "# fin"]


def test_colores_de_python():
    trozos, abierta = colorear('def saludo(n):  # hola', None)
    colores = {texto: color for texto, color in trozos}
    from orbita.ui.editor import COLORES

    assert colores["def"] == COLORES["clave"] and colores["saludo"] == COLORES["nombre"]
    assert colores["# hola"] == COLORES["comentario"] and abierta is None
    _, abierta = colorear('    """Empieza la ayuda', None)
    assert abierta == '"""'
    trozos, abierta = colorear('y termina"""  # nota', abierta)
    assert abierta is None and trozos[0][1] == COLORES["cadena"]


# Combate

def resultado(*pruebas_, problema=""):
    return Resultado(pruebas=[Prueba(n, oculta, "bien" if bien else "mal", "" if bien else "esperaba: 1\nsale:     2") for n, oculta, bien in pruebas_],
                     problema=problema)


def combatir(app, r, segundos=4.0):
    sala = app.escena
    sala.cola_hilos.put(("resultado", r))
    for _ in range(int(segundos * 60)):
        pasos(app, 0)
        if not sala.acciones and not sala.accion and not sala.disparos:
            break
    pasos(app, 5)


def test_cada_prueba_que_falla_es_un_bicho_y_al_pasar_cae(app):
    ticket = app.sectores[0].tickets[1]
    app.abrir_ticket(ticket)
    sala = app.escena
    combatir(app, resultado(("test_a", False, False), ("test_b", False, False), ("test_c", True, False)))
    assert sorted(b.nombre for b in sala.bichos if b.vivo and not b.oculto) == ["test_a", "test_b"]
    assert [b.nombre for b in sala.bichos if b.oculto] == ["test_c"]
    assert sala.escudo == 100, "el primer vistazo no hace daño"

    combatir(app, resultado(("test_a", False, True), ("test_b", False, False), ("test_c", True, False)))
    assert [b.nombre for b in sala.bichos if b.vivo and not b.oculto] == ["test_b"]
    assert sala.escudo == 100 - sala.perfil.dano, "el bicho que sigue vivo ataca"

    combatir(app, resultado(("test_a", False, True), ("test_b", False, True), ("test_c", True, False)))
    vivos = [b for b in sala.bichos if b.vivo]
    assert [b.nombre for b in vivos] == ["test_c"] and not vivos[0].oculto, "al caer los de delante, la sombra se descubre"


def test_limpiar_la_sala_da_estrellas_y_victoria(app):
    ticket = app.sectores[0].tickets[1]
    app.abrir_ticket(ticket)
    sala = app.escena
    combatir(app, resultado(("test_a", False, False), ("test_c", True, False)))
    sala.editor.lineas = ["# algo distinto del principio"]
    sala.editor.guardar()
    combatir(app, resultado(("test_a", False, True), ("test_c", True, True)))
    assert not [b for b in sala.bichos if b.vivo]
    assert sala.mejor == 3 and sala.victoria is not None
    assert app.progreso.estrellas(ticket) == 3


def test_el_escudo_a_cero_quita_la_tercera_estrella(app):
    ticket = app.sectores[0].tickets[1]
    app.abrir_ticket(ticket)
    sala = app.escena
    sala.escudo = sala.perfil.dano
    combatir(app, resultado(("test_a", False, False)))
    combatir(app, resultado(("test_a", False, False)))
    assert sala.escudo == 0
    sala.editor.lineas = ["# arreglado"]
    sala.editor.guardar()
    combatir(app, resultado(("test_a", False, True)))
    assert sala.mejor == 2


def test_codigo_que_no_arranca(app):
    app.abrir_ticket(app.sectores[0].tickets[1])
    sala = app.escena
    combatir(app, resultado(problema=f"Tu código no se puede cargar ({sala.ticket.archivo}, línea 3): SyntaxError"))
    assert [b.nombre for b in sala.bichos if b.vivo] == ["el código no arranca"]
    assert sala.editor.marca == 2


def test_el_reloj_solo_cuenta_con_la_sala_abierta(app, monkeypatch):
    import time as reloj

    ticket = app.sectores[0].tickets[1]
    ahora = [1000.0]
    monkeypatch.setattr(reloj, "monotonic", lambda: ahora[0])
    app.abrir_ticket(ticket)
    ahora[0] += 30
    app.ir_a_estacion()
    ahora[0] += 86_400
    app.abrir_ticket(ticket)
    ahora[0] += 10
    assert 39 <= app.escena.segundos() <= 41


def test_la_guia_de_la_primera_sala(app):
    app.abrir_ticket(app.sectores[0].tickets[0])
    sala = app.escena
    combatir(app, resultado(("test_saluda_por_el_nombre", False, False), ("test_otro_nombre", False, False)))
    assert sala.guia == 0 and sala.dialogo
    for paso in range(1, 5):
        pasos(app, 1, [tecla(pygame.K_RETURN)])
        pasos(app, 1, [tecla(pygame.K_RETURN)])
        pasos(app, 2)
        assert sala.guia == paso
    assert sala.dialogo.espera == "guardar"
    pasos(app, 1, [pygame.event.Event(pygame.TEXTINPUT, text="x")])
    assert sala.editor.sucio, "en el último paso se puede escribir"
    pasos(app, 1, [tecla(pygame.K_ESCAPE)])
    assert sala.guia is None and app.progreso.registro(sala.ticket)["guia_vista"]


def test_primero_dispara_el_robot_y_luego_atacan(app):
    app.abrir_ticket(app.sectores[0].tickets[1])
    sala = app.escena
    combatir(app, resultado(("test_x", True, False), ("test_a", False, False), ("test_b", False, False)))
    sala.cola_hilos.put(("resultado", resultado(("test_x", True, False), ("test_a", False, True), ("test_b", False, True))))
    pasos(app, 0)
    orden = [tipo for tipo, _ in ([sala.accion] if sala.accion else []) + sala.acciones]
    assert orden == ["disparar", "disparar", "revelar", "atacar"]
