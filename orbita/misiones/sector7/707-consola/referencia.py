from consola import main

SISTEMAS = {"oxigeno": 97, "agua": 90, "energia": 61}


def test_un_sistema_bien(capsys):
    assert main(["estado", "agua"], {"agua": 98}) == 0
    assert "agua" in capsys.readouterr().out


def test_todos_en_orden_alfabetico(capsys):
    assert main(["estado"], SISTEMAS) == 1
    lineas = capsys.readouterr().out.splitlines()
    assert [l.split()[1] for l in lineas] == ["agua", "energia", "oxigeno"]
    assert lineas[0].startswith("OK") and lineas[1].startswith("!!")


def test_noventa_justo_esta_bien(capsys):
    assert main(["estado", "agua"], SISTEMAS) == 0


def test_sistema_desconocido(capsys):
    assert main(["estado", "gravedad"], SISTEMAS) == 1
    salida = capsys.readouterr()
    assert salida.out == ""
    assert "gravedad" in salida.err


def test_orden_mal_escrita(capsys):
    assert main(["estdo"], SISTEMAS) == 2
    assert "uso" in capsys.readouterr().err
