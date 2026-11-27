import pytest

from atraque import tarifa_atraque


def test_nave_pequena_unas_horas():
    assert tarifa_atraque(3, 8) == 6.0
