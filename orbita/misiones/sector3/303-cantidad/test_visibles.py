import pytest

from validacion import leer_cantidad


def test_numero_normal():
    assert leer_cantidad("12") == 12


def test_no_es_un_numero():
    with pytest.raises(ValueError, match="número entero"):
        leer_cantidad("doce")
