from cambios import diferencias


def test_iguales():
    assert diferencias({"modo": "noche"}, {"modo": "noche"}) == {"nuevas": [], "quitadas": [], "cambiadas": {}}


def test_un_cambio_de_cada():
    antes = {"modo": "día", "brillo": 80, "alarma": True}
    despues = {"modo": "noche", "brillo": 80, "volumen": 3}
    assert diferencias(antes, despues) == {
        "nuevas": ["volumen"],
        "quitadas": ["alarma"],
        "cambiadas": {"modo": ("día", "noche")},
    }
