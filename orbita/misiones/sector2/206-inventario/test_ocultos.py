from inventario import estantes_descuadrados


def test_recuento_a_medias():
    assert estantes_descuadrados([2, 2, 2], [2]) == [(2, -2), (3, -2)]


def test_estante_nuevo():
    assert estantes_descuadrados([1], [1, 4]) == [(2, 4)]


def test_todo_vacio():
    assert estantes_descuadrados([], []) == []


def test_no_toca_las_listas():
    esperado, contado = [1, 2], [1]
    estantes_descuadrados(esperado, contado)
    assert esperado == [1, 2] and contado == [1]
