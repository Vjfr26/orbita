from energia import ranking_consumo


def test_ordena_por_consumo():
    modulos = [("cocina", 12.5), ("laboratorio", 40.0), ("dormitorios", 8.1)]
    assert ranking_consumo(modulos) == ["laboratorio", "cocina", "dormitorios"]


def test_un_modulo():
    assert ranking_consumo([("hangar", 3)]) == ["hangar"]
