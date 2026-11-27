import pytest

from tiempo import duracion


def test_horas():
    assert duracion(3725) == "1 h 02 min"


def test_cero():
    assert duracion(0) == "0 s"


def test_un_minuto_justo():
    assert duracion(60) == "1 min 00 s"


def test_una_hora_justa():
    assert duracion(3600) == "1 h 00 min"


def test_mas_de_un_dia():
    assert duracion(90061) == "25 h 01 min"


def test_decimales():
    assert duracion(59.9) == "59 s"


def test_negativa():
    with pytest.raises(ValueError):
        duracion(-1)
