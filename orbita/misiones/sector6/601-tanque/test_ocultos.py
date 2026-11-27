import pytest

from tanque import Tanque


def test_lo_que_cabe_entero_no_sobra():
    t = Tanque(100)
    assert t.llenar(60) == 0
    assert t.llenar(40) == 0
    assert t.libre() == 0
    assert t.llenar(5) == 5


def test_gastar_justo_lo_que_hay():
    t = Tanque(50)
    t.llenar(50)
    t.gastar(50)
    assert t.litros == 0


@pytest.mark.parametrize("metodo", ["llenar", "gastar"])
def test_negativos(metodo):
    t = Tanque(100)
    t.llenar(10)
    with pytest.raises(ValueError):
        getattr(t, metodo)(-5)
    assert t.litros == 10


def test_varios_tanques_no_se_mezclan():
    a, b = Tanque(10), Tanque(20)
    a.llenar(8)
    assert b.litros == 0 and b.libre() == 20
