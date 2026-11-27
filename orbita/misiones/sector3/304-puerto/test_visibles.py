import pytest

from arranque import puerto


def test_sin_puerto_usa_8080():
    assert puerto({}) == 8080


def test_puerto_mal_escrito():
    with pytest.raises(ValueError, match="no es un número"):
        puerto({"puerto": "80a0"})
