import pytest

from consumo import consumo_por_100km


def test_un_tramo():
    assert consumo_por_100km([(100, 15)]) == 15


def test_tramos_distintos():
    assert consumo_por_100km([(100, 20), (300, 30)]) == pytest.approx(12.5)


def test_con_decimales():
    assert consumo_por_100km([(3, 0.1), (7, 0.2)]) == pytest.approx(3.0)
    assert consumo_por_100km([(30, 3.7)]) == pytest.approx(12.333, abs=0.001)


def test_sin_tramos():
    with pytest.raises(ValueError):
        consumo_por_100km([])


def test_kilometros_a_cero():
    with pytest.raises(ValueError):
        consumo_por_100km([(0, 5)])
