from textos import palabras_frecuentes


def test_la_mas_repetida():
    assert palabras_frecuentes("hola mundo hola", 1) == [("hola", 2)]


def test_varias():
    assert palabras_frecuentes("a b a c b a") == [("a", 3), ("b", 2), ("c", 1)]
