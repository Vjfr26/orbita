from bodega import Bodega, Paquete


def test_vacia():
    assert Bodega(100).informe() == "DESTINO      PAQUETES       PESO\nTOTAL               0        0.0  0% ocupado"


def test_redondea_la_ocupacion():
    b = Bodega(1000)
    b.cargar(Paquete("A", 406, "Ío"))
    assert b.informe().splitlines()[-1].endswith("41% ocupado")


def test_destinos_en_orden_y_despues_de_descargar():
    b = Bodega(1000)
    for codigo, destino in [("1", "Titán"), ("2", "Calisto"), ("3", "Europa"), ("4", "Calisto")]:
        b.cargar(Paquete(codigo, 10, destino))
    b.descargar("2")
    lineas = b.informe().splitlines()
    assert [l.split()[0] for l in lineas[1:-1]] == ["Calisto", "Europa", "Titán"]
    assert lineas[1] == "Calisto             1       10.0"


def test_lleno_del_todo():
    b = Bodega(80)
    b.cargar(Paquete("A", 80, "Marte"))
    assert b.informe().endswith("100% ocupado")
