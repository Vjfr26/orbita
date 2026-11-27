import pytest

from iva import precio_con_iva


def test_iva_normal():
    assert precio_con_iva(100) == 123.0


def test_iva_reducido():
    assert precio_con_iva(10, 6) == 10.6


def test_precio_negativo():
    with pytest.raises(ValueError):
        precio_con_iva(-5)
