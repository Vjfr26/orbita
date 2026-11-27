from bascula import peso_total


def test_muy_adentro():
    assert peso_total([[[[7]]]]) == 7


def test_vacia():
    assert peso_total([]) == 0


def test_cajas_vacias_dentro():
    assert peso_total([[], [1, []]]) == 1


def test_peso_suelto():
    assert peso_total(4) == 4


def test_decimales():
    assert peso_total([1.5, [2.25]]) == 3.75
