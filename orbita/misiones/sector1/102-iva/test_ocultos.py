import pytest

from iva import precio_con_iva


def test_redondea_a_dos_decimales():
    assert precio_con_iva(19.99) == 24.59


def test_tipo_que_no_existe_en_portugal():
    with pytest.raises(ValueError):
        precio_con_iva(10, 21)


def test_precio_cero():
    assert precio_con_iva(0) == 0


def test_tipo_intermedio():
    assert precio_con_iva(50, 13) == 56.5
