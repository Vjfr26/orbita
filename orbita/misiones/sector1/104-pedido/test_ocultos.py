from pedidos import total_pedido


def test_pedido_vacio():
    assert total_pedido([]) == 0


def test_descuento_total():
    assert total_pedido([{"precio": 9.99, "cantidad": 3, "descuento": 100}]) == 0


def test_redondeo():
    assert total_pedido([{"precio": 0.1, "cantidad": 3}]) == 0.3


def test_mezcla():
    lineas = [{"precio": 12.5, "cantidad": 2, "descuento": 20}, {"precio": 3.33, "cantidad": 3}]
    assert total_pedido(lineas) == 29.99
