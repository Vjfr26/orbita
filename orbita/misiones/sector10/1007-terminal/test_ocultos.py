from bodega import Bodega, main


def orden(*argv):
    try:
        return main(list(argv))
    except SystemExit as salida:
        return salida.code


def test_descargar(tmp_path, capsys):
    archivo = str(tmp_path / "bodega.json")
    orden(archivo, "crear", "100")
    orden(archivo, "cargar", "A", "10", "Fobos")
    assert orden(archivo, "descargar", "A") == 0
    assert len(Bodega.desde_archivo(archivo)) == 0
    assert orden(archivo, "descargar", "A") == 1
    assert "A" in capsys.readouterr().err


def test_archivo_que_no_existe(tmp_path, capsys):
    assert orden(str(tmp_path / "nada.json"), "informe") == 1
    assert "nada.json" in capsys.readouterr().err


def test_orden_mal_escrita(tmp_path, capsys):
    archivo = str(tmp_path / "bodega.json")
    orden(archivo, "crear", "100")
    assert orden(archivo, "vaciar") == 2
    assert orden(archivo, "cargar", "A", "diez", "Fobos") == 2


def test_importar(tmp_path, capsys):
    archivo = str(tmp_path / "bodega.json")
    manifiesto = tmp_path / "m.csv"
    manifiesto.write_text("codigo;peso;destino\nA;10;Fobos\nB;x;Marte\nC;5;Ío\n", encoding="utf-8")
    orden(archivo, "crear", "100")
    capsys.readouterr()
    assert orden(archivo, "importar", str(manifiesto)) == 1
    assert "línea 3" in capsys.readouterr().err
    assert len(Bodega.desde_archivo(archivo)) == 2


def test_un_error_no_toca_el_archivo(tmp_path):
    archivo = tmp_path / "bodega.json"
    orden(str(archivo), "crear", "100")
    orden(str(archivo), "cargar", "A", "60", "Fobos")
    antes = archivo.read_text(encoding="utf-8")
    orden(str(archivo), "cargar", "B", "60", "Fobos")
    assert archivo.read_text(encoding="utf-8") == antes
