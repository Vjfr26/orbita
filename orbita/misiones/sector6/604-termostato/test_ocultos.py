import pytest

from termostato import Termostato


def test_al_crearlo_tambien_valida():
    with pytest.raises(ValueError):
        Termostato(-273.16)
    assert Termostato(-273.15).celsius == -273.15


def test_escribir_en_fahrenheit():
    t = Termostato(0)
    t.fahrenheit = 212
    assert t.celsius == pytest.approx(100)
    t.fahrenheit = 98.6
    assert t.celsius == pytest.approx(37)


def test_fahrenheit_imposible():
    t = Termostato(10)
    with pytest.raises(ValueError):
        t.fahrenheit = -500
    assert t.celsius == 10


def test_sigue_la_cuenta():
    t = Termostato(20)
    t.celsius = 25
    assert t.fahrenheit == pytest.approx(77)
