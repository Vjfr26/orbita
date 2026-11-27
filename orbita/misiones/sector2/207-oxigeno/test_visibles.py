from oxigeno import dias_de_oxigeno


def test_sin_recargas():
    assert dias_de_oxigeno(100, 10) == 10


def test_la_recarga_lo_compensa():
    assert dias_de_oxigeno(100, 10, cada=5, recarga=50) == 365
