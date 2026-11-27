from ajustes import leer_ajustes


def test_una_clave():
    assert leer_ajustes("modo=noche") == {"modo": "noche"}
