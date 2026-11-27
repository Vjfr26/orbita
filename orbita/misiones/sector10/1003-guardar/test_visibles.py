from bodega import Bodega, Paquete


def test_guardar_y_abrir(tmp_path):
    ruta = tmp_path / "bodega.json"
    b = Bodega(500)
    b.cargar(Paquete("C-001", 120.5, "Fobos"))
    b.cargar(Paquete("C-002", 80, "Ío"))
    b.guardar(ruta)
    otra = Bodega.desde_archivo(ruta)
    assert otra.capacidad == 500
    assert len(otra) == 2
    assert otra.buscar("C-002") == Paquete("C-002", 80, "Ío")
