from inventario import estantes_descuadrados


def test_todo_cuadra():
    assert estantes_descuadrados([5, 3, 8], [5, 3, 8]) == []


def test_falta_y_sobra():
    assert estantes_descuadrados([5, 3, 8], [4, 3, 10]) == [(1, -1), (3, 2)]
