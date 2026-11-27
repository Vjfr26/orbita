from bodega import Bodega, Paquete


def bodega_de_ejemplo():
    b = Bodega(1000)
    for codigo, peso, destino in [("A1", 50, "Fobos"), ("B2", 200, "Marte"), ("C3", 75, "Fobos")]:
        b.cargar(Paquete(codigo, peso, destino))
    return b


def test_buscar():
    b = bodega_de_ejemplo()
    assert b.buscar("B2") == Paquete("B2", 200, "Marte")
    assert b.buscar("Z9") is None


def test_descargar():
    b = bodega_de_ejemplo()
    assert b.descargar("A1").destino == "Fobos"
    assert len(b) == 2 and b.peso_total() == 275
    assert b.buscar("A1") is None
