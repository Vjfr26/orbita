from promedios import promedio_movil


def test_ventana_igual_que_la_lista():
    assert promedio_movil([4, 5, 6], 3) == [5.0]


def test_ventana_mas_grande_que_la_lista():
    assert promedio_movil([1, 2], 5) == []


def test_sin_lecturas():
    assert promedio_movil([], 2) == []


def test_redondeo():
    assert promedio_movil([1, 1, 2], 3) == [1.33]


def test_ventana_de_uno():
    assert promedio_movil([3, 7], 1) == [3.0, 7.0]
