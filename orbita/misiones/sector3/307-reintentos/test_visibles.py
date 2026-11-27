from envio import enviar_con_reintentos


def antena(fallos, resultado="recibido"):
    llamadas = []

    def enviar():
        llamadas.append(1)
        if len(llamadas) <= fallos:
            raise ConnectionError("sin señal")
        return resultado

    return enviar, llamadas


def test_a_la_primera():
    enviar, llamadas = antena(0)
    assert enviar_con_reintentos(enviar) == "recibido"
    assert len(llamadas) == 1


def test_a_la_tercera():
    enviar, llamadas = antena(2)
    assert enviar_con_reintentos(enviar) == "recibido"
    assert len(llamadas) == 3
