import pytest

from franjas import fusionar_franjas


def test_dos_que_se_pisan():
    assert fusionar_franjas([(1, 4), (3, 6)]) == [(1, 6)]


def test_desordenadas():
    assert fusionar_franjas([(8, 9), (1, 2), (2, 3)]) == [(1, 3), (8, 9)]


def test_que_solo_se_tocan():
    assert fusionar_franjas([(1, 3), (3, 5)]) == [(1, 5)]


def test_una_dentro_de_otra():
    assert fusionar_franjas([(1, 10), (2, 4)]) == [(1, 10)]


def test_al_reves():
    with pytest.raises(ValueError):
        fusionar_franjas([(5, 1)])


def test_no_cambia_la_entrada():
    franjas = [(4, 5), (1, 2)]
    fusionar_franjas(franjas)
    assert franjas == [(4, 5), (1, 2)]


def test_vacia():
    assert fusionar_franjas([]) == []
