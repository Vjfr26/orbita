import pytest

from arranque import puerto


def test_puerto_en_texto():
    assert puerto({"puerto": "9000"}) == 9000


def test_puerto_en_numero():
    assert puerto({"puerto": 443}) == 443


def test_fuera_de_rango():
    with pytest.raises(ValueError, match="65535"):
        puerto({"puerto": 70000})


def test_cero():
    with pytest.raises(ValueError, match="entre 1 y 65535"):
        puerto({"puerto": "0"})


def test_vacio():
    with pytest.raises(ValueError, match="no es un número"):
        puerto({"puerto": None})
