from almacen import recibir


def test_no_toca_el_original():
    stock = {"agua": 10}
    recibir(stock, [("agua", 5), ("sal", 1)])
    assert stock == {"agua": 10}


def test_varias_entregas_del_mismo():
    assert recibir({}, [("café", 2), ("café", 3)]) == {"café": 5}


def test_sin_entregas():
    assert recibir({"agua": 1}, []) == {"agua": 1}
