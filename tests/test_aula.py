import os
import time

import pytest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

from orbita import espacio, pruebas  # noqa: E402
from orbita.pruebas import Prueba, Resultado  # noqa: E402


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("ORBITA_ESPACIO", str(tmp_path / "Orbita"))
    monkeypatch.setenv("ORBITA_PROGRESO", str(tmp_path / "progreso.json"))
    monkeypatch.setenv("ORBITA_GENERADOS", str(tmp_path / "generados"))
    from orbita.ui.app import App
    from orbita.ui.sala import Sala

    monkeypatch.setattr(Sala, "probar", lambda self, contar=True: setattr(self, "ejecuciones", self.ejecuciones + contar))
    yield App()
    pygame.quit()


def pasos(app, n=1, eventos=()):
    app.paso(1 / 60, list(eventos))
    for _ in range(n):
        app.paso(1 / 60, [])


def tecla(k, mod=0):
    return pygame.event.Event(pygame.KEYDOWN, key=k, mod=mod, unicode="", scancode=0)


def esperar(app, condicion, segundos=20):
    fin = time.monotonic() + segundos
    while not condicion() and time.monotonic() < fin:
        pasos(app, 2)
        time.sleep(0.02)
    assert condicion()


def abrir(app, i=0):
    app.abrir_ticket(app.academia.tickets[i])
    pasos(app)
    return app.escena


def test_la_primera_vez_luna_explica_y_luego_el_ejemplo(app):
    aula = abrir(app)
    assert type(aula).__name__ == "Aula" and aula.paso == 0 and aula.pestana == "ejemplo"
    explicacion = len(app.academia.lecciones[aula.ticket.id].pasos)
    for _ in range(explicacion):
        pasos(app, 1, [tecla(pygame.K_RETURN)])   # el primer Intro termina de escribir el texto
        pasos(app, 1, [tecla(pygame.K_RETURN)])
    paso = aula.pasos[aula.paso]
    assert paso[2] == "ejecutar" and aula.dialogo.espera == "ejecutar"
    pasos(app, 1, [tecla(pygame.K_s, pygame.KMOD_LCTRL)])
    esperar(app, lambda: aula.salida is not None)
    assert aula.salida.texto == "Hola desde la Academia\nEsto es un texto\n"
    assert aula.pestana == "reto" and aula.pasos[aula.paso][1] == "mision", "tras ejecutarlo, Luna presenta el reto"
    pasos(app, 1, [tecla(pygame.K_RETURN)])
    pasos(app, 1, [tecla(pygame.K_RETURN)])
    assert aula.paso is None and aula.dialogo is None and aula.pestana == "reto"
    assert aula.registro["leccion_vista"]


def test_la_segunda_vez_va_directa_al_reto(app):
    aula = abrir(app)
    pasos(app, 1, [tecla(pygame.K_ESCAPE)])
    assert aula.paso is None and aula.registro["leccion_vista"]
    app.ir_a_estacion()
    aula = abrir(app)
    assert aula.paso is None and aula.pestana == "reto"
    aula.explicar()
    assert aula.paso == 0 and aula.pestana == "ejemplo", "el botón Explicación la repite"


def test_un_ejemplo_roto_dice_la_linea_y_no_avanza(app):
    aula = abrir(app)
    aula.paso = len(aula.pasos) - 2
    aula._mostrar_paso()
    aula.ejemplo.lineas = ['print("hola")', 'print("sin cerrar"']
    pasos(app, 1, [tecla(pygame.K_s, pygame.KMOD_LCTRL)])
    esperar(app, lambda: aula.salida is not None)
    assert aula.salida.linea == 2 and "falta cerrar" in aula.salida.error
    assert aula.ejemplo.marca == 1 and aula.pasos[aula.paso][2] == "ejecutar"
    aula.reiniciar()
    assert aula.ejemplo.texto == app.academia.lecciones[aula.ticket.id].ejemplo


def test_las_pestanas_y_ctrl_s_en_cada_una(app, monkeypatch):
    aula = abrir(app)
    aula._terminar_explicacion()
    corridas = []
    monkeypatch.setattr(aula, "ejecutar_ejemplo", lambda: corridas.append("ejemplo"))
    monkeypatch.setattr(type(aula).__mro__[1], "guardar", lambda self: corridas.append("reto"))
    (_, ejemplo, _), (_, reto, _) = aula._pestanas()
    pasos(app, 1, [pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=ejemplo.center, button=1)])
    assert aula.pestana == "ejemplo" and aula._editor_activo() is aula.ejemplo
    pasos(app, 1, [tecla(pygame.K_s, pygame.KMOD_LCTRL)])
    pasos(app, 1, [pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=reto.center, button=1)])
    assert aula.pestana == "reto" and aula._editor_activo() is aula.editor
    pasos(app, 1, [tecla(pygame.K_s, pygame.KMOD_LCTRL)])
    assert corridas == ["ejemplo", "reto"]
    pasos(app, 1, [tecla(pygame.K_TAB, pygame.KMOD_LCTRL)])
    assert aula.pestana == "ejemplo"


def test_el_reto_se_gana_como_una_sala_y_sigue_la_siguiente(app):
    aula = abrir(app)
    aula._terminar_explicacion()
    aula.cola_hilos.put(("resultado", Resultado(pruebas=[Prueba("test_la_consola_saluda_a_luna", False, "mal", "esperaba: Hola")])))
    pasos(app, 120)
    assert [b.nombre for b in aula.bichos if b.vivo] == ["test_la_consola_saluda_a_luna"]
    assert aula.combate.perfil.escenario == "academia" and aula.combate.perfil.dano <= 2
    aula.editor.lineas = ['print("Hola, Luna")']
    aula.editor.guardar()
    aula.cola_hilos.put(("resultado", Resultado(pruebas=[Prueba("test_la_consola_saluda_a_luna", False, "bien")])))
    for _ in range(400):
        pasos(app, 0)
        if aula.victoria:
            break
    assert aula.victoria and app.progreso.estrellas(aula.ticket) == 3
    texto, accion = aula._siguiente()
    assert texto == "Siguiente lección"
    accion()
    assert app.escena.ticket is app.academia.tickets[1]


def test_tras_la_ultima_leccion_el_sector_1(app):
    aula = abrir(app, len(app.academia.tickets) - 1)
    texto, accion = aula._siguiente()
    assert texto == "Al sector 1"
    accion()
    assert app.escena.ticket is app.sectores[0].tickets[0]


def test_todas_las_lecciones_se_dibujan(app):
    for i, ticket in enumerate(app.academia.tickets):
        aula = abrir(app, i)
        for nombre in ("ejemplo", "reto"):
            aula.cambiar(nombre)
            pasos(app, 1)
        assert aula.ticket is ticket


def test_el_ejemplo_con_input_se_ve_como_en_la_terminal(tmp_path):
    programa = tmp_path / "ejemplo.py"
    programa.write_text('nombre = input("¿Nombre? ")\nprint(f"Hola, {nombre}")\n', encoding="utf-8")
    assert pruebas.ejecutar_programa(programa, "Ana\n").texto == "¿Nombre? Ana\nHola, Ana\n"
    sin_respuesta = pruebas.ejecutar_programa(programa, "")
    assert sin_respuesta.linea == 1 and "input()" in sin_respuesta.error


def test_un_ejemplo_que_no_acaba_se_corta(tmp_path):
    programa = tmp_path / "ejemplo.py"
    programa.write_text("while True:\n    pass\n", encoding="utf-8")
    salida = pruebas.ejecutar_programa(programa, segundos=1)
    assert "bucle" in salida.error


@pytest.mark.parametrize("ingles, espanol", [
    ("NameError: name 'prnt' is not defined", "Python no conoce «prnt»"),
    ("SyntaxError: '(' was never closed", "falta cerrar el «(»"),
    ("SyntaxError: expected ':'", "falta «:»"),
    ("SyntaxError: unterminated string literal (detected at line 1)", "faltan las comillas"),
    ("IndentationError: expected an indented block after 'if' statement on line 3", "4 espacios hacia dentro"),
    ('TypeError: can only concatenate str (not "int") to str', "f-string"),
    ("TypeError: can't multiply sequence by non-int of type 'str'", "int()"),
    ("TypeError: cartel() takes 0 positional arguments but 2 were given", "recibe 0 datos"),
    ("ValueError: invalid literal for int() with base 10: 'hola'", "cifras"),
    ("IndexError: list index out of range", "la primera es la 0"),
    ("ZeroDivisionError: division by zero", "entre cero"),
])
def test_los_errores_se_explican_en_espanol(ingles, espanol):
    explicado = pruebas.explicar_error(ingles)
    assert espanol in explicado and explicado.split(":")[0] in ingles


def test_lo_que_no_conoce_lo_deja_como_esta():
    assert pruebas.explicar_error("RuntimeError: algo raro") == "RuntimeError: algo raro"


def test_las_lecciones_van_en_su_carpeta(app):
    ticket = app.academia.tickets[0]
    assert espacio.carpeta(ticket).parent.name == "academia"
    assert espacio.ejemplo(ticket).name == "ejemplo.py"
