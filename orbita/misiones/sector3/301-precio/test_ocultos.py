from caja import precio_final


def test_no_escribe_en_la_terminal(capsys):
    precio_final(5, 1)
    assert capsys.readouterr().out == ""


def test_cantidad_cero():
    assert precio_final(4.5, 0) == 0


def test_descuento_completo():
    assert precio_final(12, 2, 100) == 0
