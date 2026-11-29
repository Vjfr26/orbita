import re
from pathlib import Path

import pytest

ARCHIVO = Path(__file__).parent / "radar.py"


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


def test_sin_asteroides(capsys):
    _, variables = correr(capsys)
    igual(funcion(variables, "mas_cercano")([]), None, "mas_cercano([])")


def test_otros_radares(capsys):
    _, variables = correr(capsys)
    mas_cercano = funcion(variables, "mas_cercano")
    igual(mas_cercano([5, 5, 3, 9]), 3, "mas_cercano([5, 5, 3, 9])")
    igual(mas_cercano([-2, 4]), -2, "mas_cercano([-2, 4])")
    igual(mas_cercano([9, 8, 7]), 7, "mas_cercano([9, 8, 7])")
