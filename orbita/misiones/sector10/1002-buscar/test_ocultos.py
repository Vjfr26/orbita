import pytest

from bodega import Bodega, Paquete, PaqueteDuplicado, PaqueteNoEncontrado


def test_descargar_lo_que_no_esta():
    b = Bodega(100)
    with pytest.raises(PaqueteNoEncontrado):
        b.descargar("Z9")


def test_por_destino():
    b = Bodega(1000)
    for codigo, peso, destino in [("A1", 50, "Fobos"), ("B2", 200, "Marte"), ("C3", 75, "Fobos"), ("D4", 50, "Fobos")]:
        b.cargar(Paquete(codigo, peso, destino))
    assert b.por_destino() == {"Fobos": ["C3", "A1", "D4"], "Marte": ["B2"]}
    assert Bodega(10).por_destino() == {}


def test_descargar_deja_sitio_y_codigo_libre():
    b = Bodega(100)
    b.cargar(Paquete("A1", 100, "Fobos"))
    b.descargar("A1")
    b.cargar(Paquete("A1", 30, "Marte"))
    assert b.buscar("A1").destino == "Marte"


def test_lo_de_antes_sigue():
    b = Bodega(100)
    b.cargar(Paquete("A1", 10, "Fobos"))
    with pytest.raises(PaqueteDuplicado):
        b.cargar(Paquete("A1", 10, "Fobos"))
