from bodega import main


def orden(*argv):
    try:
        return main(list(argv))
    except SystemExit as salida:
        return salida.code


def test_un_dia_normal(tmp_path, capsys):
    archivo = str(tmp_path / "bodega.json")
    assert orden(archivo, "crear", "500") == 0
    assert orden(archivo, "cargar", "C-001", "120.5", "Fobos") == 0
    assert orden(archivo, "cargar", "C-002", "80", "Marte") == 0
    capsys.readouterr()
    assert orden(archivo, "informe") == 0
    salida = capsys.readouterr().out
    assert "Fobos               1      120.5" in salida
    assert salida.rstrip().endswith("40% ocupado")


def test_bodega_llena(tmp_path, capsys):
    archivo = str(tmp_path / "bodega.json")
    orden(archivo, "crear", "100")
    orden(archivo, "cargar", "A", "90", "Fobos")
    capsys.readouterr()
    assert orden(archivo, "cargar", "B", "20", "Fobos") == 1
    salida = capsys.readouterr()
    assert salida.err and not salida.out
