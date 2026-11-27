from hangar import huecos_libres


def test_mapa_pequeño():
    assert huecos_libres(["#.", ".#"]) == [(0, 1), (1, 0)]


def test_todo_ocupado():
    assert huecos_libres(["###", "###"]) == []
