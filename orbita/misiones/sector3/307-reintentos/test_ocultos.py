import pytest

from envio import enviar_con_reintentos


def antena(fallos, error=ConnectionError):
    llamadas = []

    def enviar():
        llamadas.append(1)
        if len(llamadas) <= fallos:
            raise error(f"fallo {len(llamadas)}")
        return "recibido"

    return enviar, llamadas


def test_fallan_todos():
    enviar, llamadas = antena(99)
    with pytest.raises(ConnectionError, match="fallo 3"):
        enviar_con_reintentos(enviar)
    assert len(llamadas) == 3


def test_mas_intentos():
    enviar, llamadas = antena(4)
    assert enviar_con_reintentos(enviar, intentos=5) == "recibido"
    assert len(llamadas) == 5


def test_otro_error_sale_a_la_primera():
    enviar, llamadas = antena(1, ValueError)
    with pytest.raises(ValueError):
        enviar_con_reintentos(enviar)
    assert len(llamadas) == 1


def test_un_solo_intento():
    enviar, llamadas = antena(1)
    with pytest.raises(ConnectionError):
        enviar_con_reintentos(enviar, intentos=1)
    assert len(llamadas) == 1
