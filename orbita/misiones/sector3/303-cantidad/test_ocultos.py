import pytest

from validacion import leer_cantidad


def test_con_espacios():
    assert leer_cantidad(" 7 ") == 7


def test_cero():
    with pytest.raises(ValueError, match="mayor que 0"):
        leer_cantidad("0")


def test_negativa():
    with pytest.raises(ValueError, match="mayor que 0"):
        leer_cantidad("-3")


def test_demasiadas():
    with pytest.raises(ValueError, match="999"):
        leer_cantidad("1000")


def test_el_maximo_vale():
    assert leer_cantidad("999") == 999


def test_decimales():
    with pytest.raises(ValueError, match="número entero"):
        leer_cantidad("2.5")


def test_vacio():
    with pytest.raises(ValueError, match="número entero"):
        leer_cantidad("")
