from textos import palabras_frecuentes


def test_mayusculas_y_puntuacion():
    assert palabras_frecuentes("¡Hola! hola, HOLA.", 1) == [("hola", 3)]


def test_empates_en_orden_alfabetico():
    assert palabras_frecuentes("zeta alfa beta", 2) == [("alfa", 1), ("beta", 1)]


def test_tildes():
    assert palabras_frecuentes("Órbita órbita estación", 1) == [("órbita", 2)]


def test_texto_vacio():
    assert palabras_frecuentes("") == []
