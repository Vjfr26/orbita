import pytest

from termostato import Termostato


def test_no_baja_del_cero_absoluto():
    t = Termostato(21)
    with pytest.raises(ValueError):
        t.celsius = -400
    assert t.celsius == 21


def test_fahrenheit_como_atributo():
    assert Termostato(100).fahrenheit == 212
