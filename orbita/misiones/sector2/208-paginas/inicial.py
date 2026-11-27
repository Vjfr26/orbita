from paginas import paginar


def test_primera_pagina():
    assert paginar(list(range(10)), 3, 1) == [0, 1, 2]
