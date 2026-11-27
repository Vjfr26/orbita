import pytest

from atraque import tarifa_atraque


def test_nave_pequena_unas_horas():
    assert tarifa_atraque(3, 8) == 6.0


def test_diez_metros_exactos_es_pequena():
    assert tarifa_atraque(3, 10) == 6.0


def test_nave_grande():
    assert tarifa_atraque(2, 12) == 7.0


def test_un_dia_justo_sin_descuento():
    assert tarifa_atraque(24, 8) == 48.0


def test_mas_de_un_dia_con_descuento():
    assert tarifa_atraque(25, 8) == 40.0


def test_socio():
    assert tarifa_atraque(10, 8, socio=True) == 18.0


def test_horas_no_positivas():
    with pytest.raises(ValueError):
        tarifa_atraque(0, 8)


def test_eslora_no_positiva():
    with pytest.raises(ValueError):
        tarifa_atraque(3, -1)
