from energia import ranking_consumo


def test_empates_por_orden_alfabetico():
    assert ranking_consumo([("riego", 5), ("aseos", 5), ("cocina", 9)]) == ["cocina", "aseos", "riego"]


def test_sin_modulos():
    assert ranking_consumo([]) == []


def test_no_toca_la_lista():
    modulos = [("b", 1), ("a", 2)]
    ranking_consumo(modulos)
    assert modulos == [("b", 1), ("a", 2)]


def test_ya_ordenados():
    assert ranking_consumo([("a", 3), ("b", 2), ("c", 1)]) == ["a", "b", "c"]
