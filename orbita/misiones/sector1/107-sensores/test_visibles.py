from sensores import resumen


def test_todo_bien():
    assert resumen([20, 22, 24]) == {"min": 20, "max": 24, "media": 22.0}


def test_un_sensor_caido():
    assert resumen([20, None, 24]) == {"min": 20, "max": 24, "media": 22.0}
