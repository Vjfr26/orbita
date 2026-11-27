from saludo import saludo


def test_saluda_por_el_nombre():
    assert saludo("Ana") == "Hola, Ana!"


def test_otro_nombre():
    assert saludo("Luna") == "Hola, Luna!"
