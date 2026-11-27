from oxigeno import dias_de_oxigeno


def test_recarga_que_no_alcanza():
    assert dias_de_oxigeno(100, 10, cada=5, recarga=20) == 14


def test_ni_un_dia():
    assert dias_de_oxigeno(5, 10) == 0


def test_justo_un_año():
    assert dias_de_oxigeno(3650, 10) == 365


def test_mas_de_un_año_sin_recargas():
    assert dias_de_oxigeno(10_000, 10) == 365


def test_sin_consumo():
    assert dias_de_oxigeno(50, 0) == 365
