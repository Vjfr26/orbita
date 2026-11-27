from datetime import date

from despensa import quitar_caducados

HOY = date(2026, 11, 27)


def test_lo_de_hoy_vale():
    despensa = [{"nombre": "pan", "caduca": HOY}]
    assert quitar_caducados(despensa, HOY) == 0
    assert len(despensa) == 1


def test_es_la_misma_lista():
    despensa = [{"nombre": "a", "caduca": date(2026, 1, 1)}, {"nombre": "b", "caduca": date(2027, 1, 1)}]
    la_de_la_cocina = despensa
    quitar_caducados(despensa, HOY)
    assert la_de_la_cocina is despensa
    assert [p["nombre"] for p in la_de_la_cocina] == ["b"]


def test_todo_caducado():
    despensa = [{"nombre": str(i), "caduca": date(2026, 1, 1 + i)} for i in range(10)]
    assert quitar_caducados(despensa, HOY) == 10
    assert despensa == []


def test_nada_caducado_y_vacia():
    despensa = [{"nombre": "sal", "caduca": date(2030, 1, 1)}]
    assert quitar_caducados(despensa, HOY) == 0
    assert quitar_caducados([], HOY) == 0
