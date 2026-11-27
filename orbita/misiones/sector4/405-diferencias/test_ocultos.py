from cambios import diferencias


def test_en_orden_alfabetico():
    r = diferencias({"z": 1, "b": 1}, {"y": 1, "a": 1})
    assert r["nuevas"] == ["a", "y"] and r["quitadas"] == ["b", "z"]


def test_vacios():
    assert diferencias({}, {}) == {"nuevas": [], "quitadas": [], "cambiadas": {}}


def test_none_no_es_lo_mismo_que_no_estar():
    assert diferencias({"filtro": None}, {}) == {"nuevas": [], "quitadas": ["filtro"], "cambiadas": {}}


def test_listas_que_cambian():
    r = diferencias({"turnos": ["Ana"]}, {"turnos": ["Ana", "Rui"]})
    assert r["cambiadas"] == {"turnos": (["Ana"], ["Ana", "Rui"])}


def test_no_toca_los_diccionarios():
    antes, despues = {"a": 1}, {"b": 2}
    diferencias(antes, despues)
    assert antes == {"a": 1} and despues == {"b": 2}
