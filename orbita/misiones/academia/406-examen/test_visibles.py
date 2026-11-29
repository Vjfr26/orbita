import re
from pathlib import Path

import pytest

ARCHIVO = Path(__file__).parent / "avisos.py"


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


def test_queda_poca_agua(capsys):
    _, variables = correr(capsys)
    igual(funcion(variables, "avisos")({"agua": 2, "pan": 9}), ["Queda poco: agua (2)"], "avisos({'agua': 2, 'pan': 9})")


def test_dos_avisos_en_orden(capsys):
    _, variables = correr(capsys)
    igual(funcion(variables, "avisos")({"sal": 1, "arroz": 20, "té": 0}), ["Queda poco: sal (1)", "Queda poco: té (0)"],
          "avisos({'sal': 1, 'arroz': 20, 'té': 0})")
