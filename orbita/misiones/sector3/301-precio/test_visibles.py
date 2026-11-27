from caja import precio_final


def test_sin_descuento():
    assert precio_final(10, 3) == 30


def test_con_descuento():
    assert precio_final(19.99, 2, 10) == 35.98
