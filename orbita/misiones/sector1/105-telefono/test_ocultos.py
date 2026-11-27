import pytest

from telefonos import normalizar_telefono


def test_fijo_con_00351():
    assert normalizar_telefono("00351 21 234 5678") == "+351 212 345 678"


def test_guiones_y_parentesis():
    assert normalizar_telefono("(+351) 912-345-678") == "+351 912 345 678"


def test_puntos():
    assert normalizar_telefono("912.345.678") == "+351 912 345 678"


def test_empieza_por_8():
    with pytest.raises(ValueError):
        normalizar_telefono("812345678")


def test_letras():
    with pytest.raises(ValueError):
        normalizar_telefono("91234567a")
