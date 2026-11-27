from sensores import resumen


def test_todos_caidos():
    assert resumen([None, None]) is None


def test_sin_lecturas():
    assert resumen([]) is None


def test_media_redondeada():
    assert resumen([20, 21, 21]) == {"min": 20, "max": 21, "media": 20.7}


def test_bajo_cero():
    assert resumen([-5, None, 5]) == {"min": -5, "max": 5, "media": 0.0}
