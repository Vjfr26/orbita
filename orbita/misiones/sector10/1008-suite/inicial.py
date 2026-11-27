from bodega import Bodega, Paquete


def test_cargar_y_pesar():
    b = Bodega(500)
    b.cargar(Paquete("C-001", 120.5, "Fobos"))
    assert b.peso_total() == 120.5
