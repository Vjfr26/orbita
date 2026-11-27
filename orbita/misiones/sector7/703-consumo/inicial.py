import pytest

from consumo import consumo_por_100km


def test_un_tramo():
    assert consumo_por_100km([(100, 15)]) == 15
