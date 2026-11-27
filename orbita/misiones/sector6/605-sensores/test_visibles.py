from sensores import SensorPresion


def test_la_presion_registra_y_avisa():
    s = SensorPresion("Cabina")
    s.registrar(101.3)
    assert not s.en_alarma()
    s.registrar(91)
    assert s.en_alarma()


def test_la_presion_lleva_unidad():
    s = SensorPresion("Cabina")
    s.registrar(101.3)
    assert s.describir() == "Cabina: 101.3 kPa"
