from guardias import reparto_guardias


def test_cero_dias():
    assert reparto_guardias(["Ana"], 0) == []


def test_sin_tripulantes():
    assert reparto_guardias([], 5) == []


def test_una_sola_persona():
    assert reparto_guardias(["Rui"], 3) == ["Rui", "Rui", "Rui"]


def test_no_toca_la_lista():
    equipo = ["Ana", "Rui"]
    reparto_guardias(equipo, 5)
    assert equipo == ["Ana", "Rui"]
