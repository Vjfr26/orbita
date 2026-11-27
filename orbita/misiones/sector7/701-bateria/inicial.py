from bateria import nivel_bateria


def test_bateria_llena():
    nivel_bateria(100) == "alto"


def test_bateria_media():
    assert nivel_bateria(40), "medio"


def comprobar_bateria_baja():
    assert nivel_bateria(10) == "bajo"


def test_porcentaje_imposible():
    try:
        nivel_bateria(150)
    except ValueError:
        pass
