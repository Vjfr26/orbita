from pedidos import total_pedido


def test_sin_descuentos():
    assert total_pedido([{"precio": 10, "cantidad": 2}, {"precio": 5, "cantidad": 1}]) == 25


def test_con_descuento():
    assert total_pedido([{"precio": 20, "cantidad": 2, "descuento": 10}]) == 36
