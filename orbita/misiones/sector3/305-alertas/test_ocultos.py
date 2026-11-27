from alertas import registrar_alerta


def test_devuelve_la_misma_lista():
    mias = []
    assert registrar_alerta("humo", mias) is mias
    assert mias == ["humo"]


def test_cada_llamada_una_lista_nueva():
    assert registrar_alerta("a") is not registrar_alerta("b")


def test_tres_turnos():
    for turno in ("mañana", "tarde", "noche"):
        assert registrar_alerta(turno) == [turno]
