import pytest

from telefonos import normalizar_telefono


def test_solo_cifras():
    assert normalizar_telefono("912345678") == "+351 912 345 678"


def test_ya_normalizado():
    assert normalizar_telefono("+351 912 345 678") == "+351 912 345 678"


def test_demasiado_corto():
    with pytest.raises(ValueError):
        normalizar_telefono("12345")
