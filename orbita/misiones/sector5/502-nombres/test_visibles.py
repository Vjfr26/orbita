from nombres import normalizar


def test_espacios_y_particulas():
    assert normalizar("  maría   DA silva ") == "María da Silva"


def test_mayusculas_y_minusculas():
    assert normalizar("PEDRO gomes") == "Pedro Gomes"
