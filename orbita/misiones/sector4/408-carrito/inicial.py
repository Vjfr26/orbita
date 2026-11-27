from carrito import agregar, total


def test_agregar_un_producto():
    assert agregar({}, "café") == {"café": 1}
