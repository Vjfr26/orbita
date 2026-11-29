import re
from pathlib import Path

import pytest

ARCHIVO = Path(__file__).parent / "inventario.py"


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


def test_devuelve_el_mismo_inventario(capsys):
    _, variables = correr(capsys)
    inventario = {"sal": 1}
    if funcion(variables, "guardar")(inventario, "sal", 2) is not inventario:
        pytest.fail("Devuelve el mismo diccionario que te pasan, cambiado.", pytrace=False)
    igual(inventario, {"sal": 3}, "El inventario después de guardar")


def test_varias_entradas(capsys):
    _, variables = correr(capsys)
    guardar = funcion(variables, "guardar")
    inventario = {}
    for cosa, cantidad in (("agua", 2), ("pan", 1), ("agua", 3), ("pan", 0)):
        guardar(inventario, cosa, cantidad)
    igual(inventario, {"agua": 5, "pan": 1}, "Tras guardar agua 2, pan 1, agua 3 y pan 0")
