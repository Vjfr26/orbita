from saludo import saludo


def test_sin_nombre_saluda_a_la_tripulacion():
    assert saludo("") == "Hola, tripulante!"


def test_solo_espacios():
    assert saludo("   ") == "Hola, tripulante!"


def test_limpia_y_pone_mayuscula():
    assert saludo("  ana ") == "Hola, Ana!"
