from sensores import Sensor, SensorPresion, SensorRadiacion


def test_sigue_siendo_un_sensor():
    s = SensorPresion("Esclusa")
    assert isinstance(s, Sensor)
    assert (s.minimo, s.maximo) == (95, 105)
    s.registrar(105)
    assert not s.en_alarma()
    s.registrar(105.1)
    assert s.en_alarma()


def test_presion_sin_lecturas():
    assert SensorPresion("Cabina").describir() == "Cabina: —"


def test_radiacion_sin_lecturas():
    assert SensorRadiacion("Reactor", 20).en_alarma() is False


def test_radiacion_mira_la_media_de_las_tres_ultimas():
    s = SensorRadiacion("Reactor", 20)
    for valor in (5, 50, 10, 10):
        s.registrar(valor)
    assert s.en_alarma()
    s.registrar(10)
    assert not s.en_alarma()


def test_el_sensor_base_no_cambia():
    s = Sensor("Agua", 0, 10)
    assert s.describir() == "Agua: —"
    s.registrar(11)
    assert s.en_alarma() and s.describir() == "Agua: 11"
