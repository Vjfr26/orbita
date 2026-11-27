from almacen import recibir


def test_suma_a_lo_que_hay():
    assert recibir({"agua": 10}, [("agua", 5)]) == {"agua": 15}


def test_producto_nuevo():
    assert recibir({"agua": 10}, [("filtros", 3)]) == {"agua": 10, "filtros": 3}
