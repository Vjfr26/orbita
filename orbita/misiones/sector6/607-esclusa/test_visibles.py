import pytest

from esclusa import Esclusa, pasar_carga


def test_with_abre_y_cierra():
    e = Esclusa()
    with e:
        assert e.abierta
    assert not e.abierta
    assert e.registro == ["abrir", "cerrar"]


def test_una_caja_mala_no_deja_la_esclusa_abierta():
    e = Esclusa()
    with pytest.raises(ValueError):
        pasar_carga(e, [12, -3, 8])
    assert not e.abierta
    assert e.registro == ["abrir", "caja 12", "cerrar"]
