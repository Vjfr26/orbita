from accesos import limpiar_accesos


def test_vacia():
    assert limpiar_accesos([]) == []


def test_todas_iguales():
    assert limpiar_accesos(["A1", "A1", "A1"]) == ["A1"]


def test_tarjetas_con_letras():
    assert limpiar_accesos(["B7", "A2", "B7", "C1", "A2"]) == ["B7", "A2", "C1"]


def test_no_toca_la_lista():
    tarjetas = [1, 1, 2]
    limpiar_accesos(tarjetas)
    assert tarjetas == [1, 1, 2]
