from bodega import Bodega, Paquete


def test_informe():
    b = Bodega(500)
    b.cargar(Paquete("C-001", 120.5, "Fobos"))
    b.cargar(Paquete("C-002", 80, "Marte"))
    b.cargar(Paquete("C-003", 30, "Fobos"))
    assert b.informe() == (
        "DESTINO      PAQUETES       PESO\n"
        "Fobos               2      150.5\n"
        "Marte               1       80.0\n"
        "TOTAL               3      230.5  46% ocupado"
    )
