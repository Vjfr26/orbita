import pytest

from tanque import Tanque


def test_llenar_sin_pasarse():
    t = Tanque(100)
    sobra = t.llenar(130)
    assert t.litros == 100
    assert sobra == 30


def test_gastar_mas_de_lo_que_hay():
    t = Tanque(100)
    t.llenar(40)
    with pytest.raises(ValueError):
        t.gastar(52)
    assert t.litros == 40
