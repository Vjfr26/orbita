from accesos import limpiar_accesos


def test_quita_repetidos_sin_desordenar():
    assert limpiar_accesos([30, 10, 30, 20, 10]) == [30, 10, 20]


def test_sin_repetidos_no_cambia_nada():
    assert limpiar_accesos([5, 3, 9]) == [5, 3, 9]
