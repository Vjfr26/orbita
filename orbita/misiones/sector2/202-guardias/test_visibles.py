from guardias import reparto_guardias


def test_tres_dias():
    assert reparto_guardias(["Ana", "Rui", "Sofía"], 3) == ["Ana", "Rui", "Sofía"]


def test_una_semana():
    assert reparto_guardias(["Ana", "Rui", "Sofía"], 7) == ["Ana", "Rui", "Sofía", "Ana", "Rui", "Sofía", "Ana"]
