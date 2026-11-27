from buscador import buscar


def test_sin_acento_encuentra_con_acento():
    assert buscar(["Presión baja en el módulo 2", "Todo bien"], "presion") == ["Presión baja en el módulo 2"]


def test_sin_mirar_mayusculas():
    assert buscar(["ALERTA de humo", "nada"], "alerta") == ["ALERTA de humo"]
