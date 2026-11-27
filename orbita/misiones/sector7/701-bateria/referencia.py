import pytest

from bateria import nivel_bateria


def test_bateria_llena():
    assert nivel_bateria(100) == "alto"


def test_bateria_media():
    assert nivel_bateria(40) == "medio"


def test_bateria_baja():
    assert nivel_bateria(10) == "bajo"


def test_porcentaje_imposible():
    with pytest.raises(ValueError):
        nivel_bateria(150)


@pytest.mark.parametrize("porcentaje, nivel", [(60, "alto"), (59, "medio"), (25, "medio"), (24, "bajo"),
                                               (6, "bajo"), (5, "crítico"), (0, "crítico")])
def test_bordes(porcentaje, nivel):
    assert nivel_bateria(porcentaje) == nivel
