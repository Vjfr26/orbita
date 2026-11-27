from decimal import Decimal

from cantina import repartir, total_ticket


def test_tres_cafes():
    assert total_ticket([("0.10", 3)]) == Decimal("0.30")


def test_repartir_diez_entre_tres():
    partes = repartir(Decimal("10.00"), 3)
    assert partes == [Decimal("3.34"), Decimal("3.33"), Decimal("3.33")]
    assert sum(partes) == Decimal("10.00")
