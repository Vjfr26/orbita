from paginas import paginar

MENSAJES = list(range(10))


def test_primera_pagina():
    assert paginar(MENSAJES, 3, 1) == [0, 1, 2]


def test_segunda_pagina():
    assert paginar(MENSAJES, 3, 2) == [3, 4, 5]


def test_ultima_pagina_a_medias():
    assert paginar(MENSAJES, 3, 4) == [9]


def test_despues_del_final():
    assert paginar(MENSAJES, 3, 5) == []


def test_pagina_cero_y_negativas():
    assert paginar(MENSAJES, 3, 0) == []
    assert paginar(MENSAJES, 3, -1) == []


def test_tamaños_raros():
    assert paginar(MENSAJES, 0, 1) == []
    assert paginar(MENSAJES, -2, 1) == []
