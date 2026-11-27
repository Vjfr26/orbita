from alertas import registrar_alerta


def test_dos_turnos_no_se_mezclan():
    registrar_alerta("fuga en el módulo 3")
    noche = registrar_alerta("puerta abierta")
    assert noche == ["puerta abierta"]


def test_con_una_lista_propia():
    mias = ["ruido en la bomba"]
    assert registrar_alerta("presión baja", mias) == ["ruido en la bomba", "presión baja"]
