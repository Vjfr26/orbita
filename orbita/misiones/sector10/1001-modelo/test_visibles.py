import pytest

from bodega import Bodega, BodegaLlena, Paquete


def test_cargar_y_pesar():
    b = Bodega(500)
    b.cargar(Paquete("C-001", 120.5, "Fobos"))
    b.cargar(Paquete("C-002", 80, "Marte"))
    assert len(b) == 2
    assert b.peso_total() == pytest.approx(200.5)


def test_no_cabe():
    b = Bodega(100)
    b.cargar(Paquete("C-001", 90, "Fobos"))
    with pytest.raises(BodegaLlena):
        b.cargar(Paquete("C-002", 20, "Fobos"))
    assert len(b) == 1
    assert b.peso_total() == 90
