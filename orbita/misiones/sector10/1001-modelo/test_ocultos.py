import pytest

from bodega import Bodega, BodegaLlena, Paquete, PaqueteDuplicado


def test_justo_hasta_arriba():
    b = Bodega(100)
    b.cargar(Paquete("A", 60, "Fobos"))
    b.cargar(Paquete("B", 40, "Fobos"))
    assert b.peso_total() == 100
    with pytest.raises(BodegaLlena):
        b.cargar(Paquete("C", 0.1, "Fobos"))


def test_duplicado():
    b = Bodega(500)
    b.cargar(Paquete("C-001", 10, "Fobos"))
    with pytest.raises(PaqueteDuplicado):
        b.cargar(Paquete("C-001", 5, "Marte"))
    assert len(b) == 1


@pytest.mark.parametrize("peso", [0, -3])
def test_peso_imposible(peso):
    with pytest.raises(ValueError):
        Paquete("C-001", peso, "Fobos")


def test_vacia():
    b = Bodega(10)
    assert len(b) == 0 and b.peso_total() == 0
