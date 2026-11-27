from tiempo import duracion


def test_segundos():
    assert duracion(45) == "45 s"


def test_minutos_y_segundos():
    assert duracion(125) == "2 min 05 s"
