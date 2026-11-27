import pytest

from bodega import Bodega, BodegaLlena, Paquete, main


def orden(*argv):
    try:
        return main(list(argv))
    except SystemExit as salida:
        return salida.code


def test_cargar_y_pesar():
    b = Bodega(500)
    b.cargar(Paquete("C-001", 120.5, "Fobos"))
    assert b.peso_total() == 120.5


def test_justo_hasta_arriba():
    b = Bodega(100)
    b.cargar(Paquete("A", 100, "Fobos"))
    with pytest.raises(BodegaLlena):
        b.cargar(Paquete("B", 1, "Fobos"))


def test_descargar_resta():
    b = Bodega(100)
    b.cargar(Paquete("A", 70, "Fobos"))
    b.descargar("A")
    assert b.peso_total() == 0
    b.cargar(Paquete("B", 100, "Fobos"))


def test_por_destino_del_mas_pesado():
    b = Bodega(100)
    b.cargar(Paquete("A", 1, "Fobos"))
    b.cargar(Paquete("B", 9, "Fobos"))
    assert b.por_destino() == {"Fobos": ["B", "A"]}


def test_importar_con_coma(tmp_path):
    ruta = tmp_path / "m.csv"
    ruta.write_text("codigo;peso;destino\nA;2,5;Fobos\n", encoding="utf-8")
    b = Bodega(100)
    assert b.importar_csv(ruta) == []
    assert b.peso_total() == 2.5


def test_ocupacion_redondeada():
    b = Bodega(1000)
    b.cargar(Paquete("A", 406, "Ío"))
    assert b.informe().endswith("41% ocupado")


def test_main_con_la_bodega_llena(tmp_path):
    archivo = str(tmp_path / "b.json")
    orden(archivo, "crear", "10")
    assert orden(archivo, "cargar", "A", "20", "Fobos") == 1
