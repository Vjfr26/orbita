from bascula import peso_total


def test_sin_cajas_dentro():
    assert peso_total([2, 3, 5]) == 10


def test_una_caja_dentro():
    assert peso_total([1, [2, 3], 4]) == 10
