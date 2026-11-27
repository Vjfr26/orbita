from consola import main


def test_un_sistema_bien(capsys):
    assert main(["estado", "agua"], {"agua": 98}) == 0
    assert "agua" in capsys.readouterr().out
