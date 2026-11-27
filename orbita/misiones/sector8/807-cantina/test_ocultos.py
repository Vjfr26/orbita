from decimal import Decimal

from cantina import repartir, total_ticket


def test_medio_centimo_hacia_arriba():
    assert total_ticket([("0.335", 3)]) == Decimal("1.01")
    assert total_ticket([("1.005", 1)]) == Decimal("1.01")


def test_descuento():
    assert total_ticket([("19.99", 1)], 15) == Decimal("16.99")
    assert total_ticket([("2.35", 4), ("1.10", 2)], 10) == Decimal("10.44")


def test_un_dia_entero():
    lineas = [("0.10", 1)] * 1000 + [("2.35", 1)] * 333
    assert total_ticket(lineas) == Decimal("882.55")


def test_repartir_exacto_y_con_sobras():
    assert repartir(Decimal("9.00"), 3) == [Decimal("3.00")] * 3
    partes = repartir(Decimal("0.05"), 4)
    assert partes == [Decimal("0.02"), Decimal("0.01"), Decimal("0.01"), Decimal("0.01")]
    assert sum(repartir(Decimal("100.01"), 7)) == Decimal("100.01")
