import re
from pathlib import Path

import pytest

ARCHIVO = Path(__file__).parent / "ascensor.py"


def correr(capsys, monkeypatch=None, respuestas=(), **cambios):
    """Ejecuta tu programa como en la terminal; si hace falta, con otro valor en alguna variable."""
    codigo = ARCHIVO.read_text(encoding="utf-8")
    for nombre, valor in cambios.items():
        codigo = re.sub(rf"^{nombre}\s*=.*$", f"{nombre} = {valor!r}", codigo, count=1, flags=re.M)
    if monkeypatch is not None:
        quedan = list(respuestas)

        def contestar(texto=""):
            if not quedan:
                pytest.fail("Tu programa pregunta más veces de las que debería.", pytrace=False)
            return quedan.pop(0)

        monkeypatch.setattr("builtins.input", contestar)
    variables = {"__name__": "__main__"}
    exec(compile(codigo, str(ARCHIVO), "exec"), variables)
    return capsys.readouterr().out.splitlines(), variables


def consola(lineas, esperado):
    if lineas != esperado:
        pytest.fail("La consola tiene que decir:\nesperaba: " + (" · ".join(esperado) or "(nada)") +
                    "\nsale:     " + (" · ".join(lineas) or "(nada)"), pytrace=False)


def usa(palabra, explicacion):
    if palabra not in ARCHIVO.read_text(encoding="utf-8"):
        pytest.fail(explicacion, pytrace=False)


def funcion(variables, nombre):
    f = variables.get(nombre)
    if not callable(f):
        pytest.fail(f"No encuentro la función {nombre}: créala con def {nombre}(...):", pytrace=False)
    return f


def igual(real, esperado, que):
    if real != esperado:
        pytest.fail(f"{que}\nesperaba: {esperado!r}\nsale:     {real!r}", pytrace=False)


def test_las_plantas_de_los_bordes(capsys, monkeypatch):
    for planta in ("0", "5"):
        lineas, _ = correr(capsys, monkeypatch, [planta])
        consola(lineas, [f"Vamos a la planta {planta}"])


def test_sotanos(capsys, monkeypatch):
    lineas, _ = correr(capsys, monkeypatch, ["-1"])
    consola(lineas, ["Aquí no hay sótanos"])


def test_la_sexta(capsys, monkeypatch):
    lineas, _ = correr(capsys, monkeypatch, ["6"])
    consola(lineas, ["Esa planta no existe"])
