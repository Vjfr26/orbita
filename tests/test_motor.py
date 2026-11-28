from datetime import date

import pytest

from orbita import espacio, pruebas
from orbita.contenido import cargar_sectores
from orbita.progreso import Progreso, estrellas_de, rango

SECTOR = cargar_sectores()[0]
SALUDO = SECTOR.tickets[0]


@pytest.fixture
def mi_espacio(tmp_path, monkeypatch):
    monkeypatch.setenv("ORBITA_ESPACIO", str(tmp_path / "Orbita"))


def test_preparar_deja_el_ticket_listo_para_abrir_en_el_editor(mi_espacio):
    carpeta = espacio.preparar(SALUDO)
    assert (carpeta / "saludo.py").read_text() == SALUDO.leer("inicial.py")
    assert (carpeta / "test_saludo.py").is_file()
    assert "ORB-101" in (carpeta / "TICKET.md").read_text()
    (carpeta / "saludo.py").write_text("# mi trabajo\n")
    espacio.preparar(SALUDO)
    assert (carpeta / "saludo.py").read_text() == "# mi trabajo\n", "no pisa lo que ya escribiste"


def test_un_error_de_sintaxis_se_explica_con_la_linea(mi_espacio):
    carpeta = espacio.preparar(SALUDO)
    (carpeta / "saludo.py").write_text("def saludo(nombre)\n    return 1\n")
    r = pruebas.ejecutar(SALUDO, carpeta)
    assert "no se puede cargar" in r.problema and "línea 1" in r.problema
    assert not r.visibles_bien


def test_un_bucle_infinito_solo_tumba_su_prueba(mi_espacio, monkeypatch):
    monkeypatch.setattr(pruebas, "POR_PRUEBA", 1)
    carpeta = espacio.preparar(SALUDO)
    (carpeta / "saludo.py").write_text(
        'def saludo(nombre):\n    while nombre == "Ana":\n        pass\n    return f"Hola, {nombre}!"\n'
    )
    r = pruebas.ejecutar(SALUDO, carpeta)
    assert not r.problema
    colgadas = [p for p in r.pruebas if "sin terminar" in p.mensaje]
    assert colgadas and all(not p.bien for p in colgadas)
    assert colgadas[0].mensaje.startswith("Esta prueba lleva más de 1 s")
    assert any(p.bien for p in r.pruebas), "las demás pruebas siguen corriendo"


def test_un_bucle_al_cargar_no_cuelga_el_juego(mi_espacio):
    carpeta = espacio.preparar(SALUDO)
    (carpeta / "saludo.py").write_text("while True:\n    pass\n")
    original = pruebas.SEGUNDOS
    pruebas.SEGUNDOS = 3
    try:
        r = pruebas.ejecutar(SALUDO, carpeta)
    finally:
        pruebas.SEGUNDOS = original
    assert "no han terminado" in r.problema


def test_el_fallo_dice_lo_que_esperaba_y_lo_que_salio(mi_espacio):
    r = pruebas.ejecutar(SALUDO, espacio.preparar(SALUDO))
    fallo = r.primer_fallo
    assert fallo and not fallo.oculta
    assert "Hola, !" in fallo.mensaje and "Hola, Ana!" in fallo.mensaje


def test_estrellas():
    class R:
        def __init__(self, v, o):
            self.visibles_bien, self.ocultas_bien = v, o

    assert estrellas_de(R(False, False), 10, 5) == 0
    assert estrellas_de(R(True, False), 10, 5) == 1
    assert estrellas_de(R(True, True), 600, 5) == 2
    assert estrellas_de(R(True, True), 120, 5) == 3


def test_progreso_xp_rango_racha_y_logros(tmp_path):
    p = Progreso(ruta=tmp_path / "progreso.json")
    r = p.completar(SALUDO, 3, 60, ejecuciones=1, sector=SECTOR, hoy=date(2026, 11, 25))
    assert r.xp == SALUDO.xp and r.estrellas == 3
    assert "Primer arreglo" in r.logros and "Tres estrellas" in r.logros and "A la primera" in r.logros
    assert r.racha == 1
    again = p.completar(SALUDO, 3, 50, ejecuciones=4, hoy=date(2026, 11, 26))
    assert again.xp == 0, "repetir con las mismas estrellas no da más XP"
    assert again.racha == 2
    cargado = Progreso.cargar(tmp_path / "progreso.json")
    assert cargado.xp == SALUDO.xp and cargado.estrellas(SALUDO) == 3
    assert cargado.tickets["ORB-101"]["mejor_segundos"] == 50
    assert cargado.racha_vigente(date(2026, 11, 27)) == 2 and cargado.racha_vigente(date(2026, 11, 29)) == 0


def test_mejorar_estrellas_da_solo_la_diferencia(tmp_path):
    p = Progreso(ruta=tmp_path / "p.json")
    assert p.completar(SALUDO, 1, 60, 3).xp == round(SALUDO.xp / 3)
    assert p.completar(SALUDO, 3, 60, 3).xp == round(SALUDO.xp * 2 / 3)


def test_rangos():
    assert rango(0)[0] == "Aprendiz"
    assert rango(450)[0] == "Becario de guardia"
    assert rango(520)[0] == "Junior"
    assert rango(99999)[2] is None


def test_los_tickets_se_abren_en_orden(tmp_path):
    p = Progreso(ruta=tmp_path / "p.json")
    assert p.abierto(SECTOR, 0) and not p.abierto(SECTOR, 1)
    p.completar(SALUDO, 1, 60, 1)
    assert p.abierto(SECTOR, 1)


def _ticket(ident):
    return next(t for s in cargar_sectores() for t in s.tickets if t.id == ident)


def test_dice_en_que_linea_de_tu_codigo_se_paro(mi_espacio):
    stock = _ticket("ORB-401")
    r = pruebas.ejecutar(stock, espacio.preparar(stock))
    fallo = next(p for p in r.pruebas if "KeyError" in p.mensaje)
    assert fallo.donde == "almacen.py, línea 3 (recibir): stock[producto] += cantidad"


def test_los_avisos_de_pytest_salen_en_espanol(mi_espacio):
    inventario = _ticket("ORB-206")
    r = pruebas.ejecutar(inventario, espacio.preparar(inventario))
    fallo = r.primer_fallo
    assert "Faltan 2 (el primero: (1, -1))" in fallo.mensaje
    assert "Right contains" not in fallo.mensaje and not fallo.donde

    saludo = pruebas.ejecutar(SALUDO, espacio.preparar(SALUDO))
    mensaje = saludo.primer_fallo.mensaje
    assert "esperaba: Hola, Ana!" in mensaje and "sale:     Hola, !" in mensaje


def test_lo_que_lance_tu_codigo_no_se_queda_vivo(tmp_path):
    import os
    import time

    marca = tmp_path / "pid"
    (tmp_path / "test_lanza.py").write_text(
        "import subprocess\n"
        "def test_lanza():\n"
        f"    p = subprocess.Popen(['sleep', '60'])\n"
        f"    open({str(marca)!r}, 'w').write(str(p.pid))\n",
        encoding="utf-8",
    )
    r = pruebas.correr_pytest(tmp_path, set())
    assert [p.estado for p in r.pruebas] == ["bien"]
    pid = int(marca.read_text())
    time.sleep(0.2)
    try:
        os.kill(pid, 0)
        vivo = open(f"/proc/{pid}/stat").read().split()[2] != "Z"
    except (ProcessLookupError, FileNotFoundError):
        vivo = False
    assert not vivo, "el sleep que lanzó la prueba sigue corriendo"


def test_un_progreso_estropeado_no_tumba_el_juego(tmp_path):
    import json

    ruta = tmp_path / "progreso.json"
    for contenido in ("[]", '{"xp": "mucho", "tickets": [], "logros": {"a": 1}, "practica": {"ejercicios": []}}',
                      '{"xp": true, "tickets": {"ORB-101": 3}, "ajustes": "no"}', "no es json"):
        ruta.write_text(contenido, encoding="utf-8")
        p = Progreso.cargar(ruta)
        assert p.xp == 0 and p.tickets == {} and p.logros == [] and p.ajustes == {} and p.ejercicios == {}
        p.guardar()
        assert json.loads(ruta.read_text())["xp"] == 0


def test_un_ejercicio_guardado_con_nombre_raro_no_se_monta(tmp_path, monkeypatch):
    from orbita import practica

    monkeypatch.setenv("ORBITA_GENERADOS", str(tmp_path / "gen"))
    plantilla = next(iter(practica.generador.PLANTILLAS))
    for ident in ("../../fuera", "DIA-..", "GEN-1/../../x", "", "OTRO-1"):
        assert practica.reabrir(ident, {"modo": "generado", "plantilla": plantilla, "semilla": 1}, cargar_sectores()) is None
    assert practica.reabrir("GEN-12345", {"modo": "generado", "plantilla": plantilla, "semilla": "1"}, cargar_sectores()) is None
    assert practica.reabrir("GEN-12345", {"modo": "generado", "plantilla": plantilla, "semilla": 12345}, cargar_sectores()) is not None
    assert not (tmp_path / "fuera").exists()
