import pytest

from ajustes import leer_ajustes


def test_una_clave():
    assert leer_ajustes("modo=noche") == {"modo": "noche"}


def test_espacios():
    assert leer_ajustes("  modo =  noche  ") == {"modo": "noche"}


def test_comentarios_y_lineas_vacias():
    assert leer_ajustes("# luces\n\nbrillo = 80\n") == {"brillo": 80}


def test_si_y_no():
    assert leer_ajustes("alarma = si\nmusica = no") == {"alarma": True, "musica": False}


def test_numeros():
    assert leer_ajustes("brillo = 80\nversion = 2.1") == {"brillo": 80, "version": "2.1"}


def test_igual_dentro_del_valor():
    assert leer_ajustes("url = http://tierra/?canal=3") == {"url": "http://tierra/?canal=3"}


def test_error_con_numero_de_linea():
    with pytest.raises(ValueError, match="Línea 3"):
        leer_ajustes("# radio\nmodo = noche\nesto no vale")


def test_la_ultima_gana():
    assert leer_ajustes("modo = día\nmodo = noche") == {"modo": "noche"}
