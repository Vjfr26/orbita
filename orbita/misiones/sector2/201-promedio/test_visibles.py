from promedios import promedio_movil


def test_cuatro_lecturas_ventana_dos():
    assert promedio_movil([1, 2, 3, 4], 2) == [1.5, 2.5, 3.5]


def test_ventana_de_tres():
    assert promedio_movil([10, 20, 30, 40, 50], 3) == [20.0, 30.0, 40.0]
